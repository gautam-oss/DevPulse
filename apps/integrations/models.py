"""Models for GitHub and CI/CD data ingested by DevPulse."""
from django.db import models
from core.models import BaseModel
from apps.users.models import User, Organization


class Repository(BaseModel):
    """A tracked GitHub repository."""
    org = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="repositories", null=True, blank=True)
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="repositories")

    github_repo_id = models.CharField(max_length=50, unique=True)
    full_name = models.CharField(max_length=300, db_index=True)   # e.g. "acme/api"
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    url = models.URLField()
    default_branch = models.CharField(max_length=200, default="main")
    language = models.CharField(max_length=100, blank=True)
    is_private = models.BooleanField(default=False)

    # Sync bookkeeping
    last_synced_at = models.DateTimeField(null=True, blank=True)
    webhook_secret = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "repositories"
        verbose_name_plural = "repositories"

    def __str__(self):
        return self.full_name


class Commit(BaseModel):
    """A git commit ingested from GitHub."""
    repository = models.ForeignKey(Repository, on_delete=models.CASCADE, related_name="commits")
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="commits")

    sha = models.CharField(max_length=40, db_index=True)
    message = models.TextField()
    author_name = models.CharField(max_length=200)
    author_email = models.CharField(max_length=254)
    committed_at = models.DateTimeField(db_index=True)

    additions = models.IntegerField(default=0)
    deletions = models.IntegerField(default=0)
    files_changed = models.IntegerField(default=0)

    url = models.URLField(blank=True)

    class Meta:
        db_table = "commits"
        unique_together = [("repository", "sha")]
        ordering = ["-committed_at"]

    def __str__(self):
        return f"{self.sha[:7]} — {self.message[:60]}"

    @property
    def net_lines(self):
        return self.additions - self.deletions


class PullRequest(BaseModel):
    """A GitHub Pull Request."""
    class State(models.TextChoices):
        OPEN = "open", "Open"
        CLOSED = "closed", "Closed"
        MERGED = "merged", "Merged"

    repository = models.ForeignKey(Repository, on_delete=models.CASCADE, related_name="pull_requests")
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="pull_requests")

    github_pr_id = models.IntegerField(db_index=True)
    number = models.IntegerField()
    title = models.CharField(max_length=500)
    body = models.TextField(blank=True)
    state = models.CharField(max_length=20, choices=State.choices, default=State.OPEN, db_index=True)

    head_branch = models.CharField(max_length=300)
    base_branch = models.CharField(max_length=300)

    opened_at = models.DateTimeField()
    closed_at = models.DateTimeField(null=True, blank=True)
    merged_at = models.DateTimeField(null=True, blank=True)

    additions = models.IntegerField(default=0)
    deletions = models.IntegerField(default=0)
    changed_files = models.IntegerField(default=0)
    commits_count = models.IntegerField(default=0)
    review_comments_count = models.IntegerField(default=0)

    url = models.URLField(blank=True)

    class Meta:
        db_table = "pull_requests"
        unique_together = [("repository", "number")]
        ordering = ["-opened_at"]

    def __str__(self):
        return f"#{self.number} {self.title}"

    @property
    def cycle_time_hours(self):
        """Hours from open to merge/close."""
        end = self.merged_at or self.closed_at
        if end and self.opened_at:
            return round((end - self.opened_at).total_seconds() / 3600, 2)
        return None


class CIRun(BaseModel):
    """A CI/CD pipeline run (GitHub Actions or Jenkins)."""
    class Provider(models.TextChoices):
        GITHUB_ACTIONS = "github_actions", "GitHub Actions"
        JENKINS = "jenkins", "Jenkins"

    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        IN_PROGRESS = "in_progress", "In Progress"
        SUCCESS = "success", "Success"
        FAILURE = "failure", "Failure"
        CANCELLED = "cancelled", "Cancelled"
        SKIPPED = "skipped", "Skipped"

    repository = models.ForeignKey(Repository, on_delete=models.CASCADE, related_name="ci_runs")
    triggered_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="ci_runs")

    provider = models.CharField(max_length=30, choices=Provider.choices)
    external_id = models.CharField(max_length=200, db_index=True)
    name = models.CharField(max_length=300)
    branch = models.CharField(max_length=300, blank=True)
    commit_sha = models.CharField(max_length=40, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, db_index=True)

    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    url = models.URLField(blank=True)

    class Meta:
        db_table = "ci_runs"
        unique_together = [("provider", "external_id")]
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.provider} / {self.name} ({self.status})"

    @property
    def duration_seconds(self):
        if self.started_at and self.finished_at:
            return round((self.finished_at - self.started_at).total_seconds())
        return None
