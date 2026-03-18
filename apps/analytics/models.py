"""
Daily/weekly pre-aggregated metrics snapshots.
These are computed by Celery tasks and serve as the fast read layer
for the dashboard — avoids expensive GROUP BY queries on every request.
"""
from django.db import models
from core.models import BaseModel
from apps.users.models import User, Organization
from apps.integrations.models import Repository


class DeveloperMetricSnapshot(BaseModel):
    """Daily rollup of activity for one developer in one repo."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="metric_snapshots")
    repository = models.ForeignKey(Repository, on_delete=models.CASCADE, related_name="metric_snapshots")

    date = models.DateField(db_index=True)

    commits_count = models.IntegerField(default=0)
    lines_added = models.IntegerField(default=0)
    lines_deleted = models.IntegerField(default=0)
    files_changed = models.IntegerField(default=0)

    prs_opened = models.IntegerField(default=0)
    prs_merged = models.IntegerField(default=0)
    prs_reviewed = models.IntegerField(default=0)
    avg_pr_cycle_time_hours = models.FloatField(null=True, blank=True)

    ci_runs_triggered = models.IntegerField(default=0)
    ci_success_rate = models.FloatField(null=True, blank=True)   # 0.0–1.0

    class Meta:
        db_table = "developer_metric_snapshots"
        unique_together = [("user", "repository", "date")]
        ordering = ["-date"]

    def __str__(self):
        return f"{self.user} / {self.repository.name} / {self.date}"


class TeamMetricSnapshot(BaseModel):
    """Daily rollup aggregated across an entire org."""
    org = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="metric_snapshots")
    date = models.DateField(db_index=True)

    total_commits = models.IntegerField(default=0)
    active_contributors = models.IntegerField(default=0)

    prs_opened = models.IntegerField(default=0)
    prs_merged = models.IntegerField(default=0)
    avg_pr_cycle_time_hours = models.FloatField(null=True, blank=True)

    ci_success_rate = models.FloatField(null=True, blank=True)
    deployment_frequency = models.FloatField(null=True, blank=True)  # deploys/day

    class Meta:
        db_table = "team_metric_snapshots"
        unique_together = [("org", "date")]
        ordering = ["-date"]
