from django.db import models
from core.models import BaseModel
from apps.users.models import User


class Notification(BaseModel):
    class Kind(models.TextChoices):
        CI_FAILURE = "ci_failure", "CI Failure"
        PR_REVIEW_NEEDED = "pr_review_needed", "PR Review Needed"
        DEPLOY_SUCCESS = "deploy_success", "Deploy Success"
        WEEKLY_DIGEST = "weekly_digest", "Weekly Digest"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    kind = models.CharField(max_length=50, choices=Kind.choices)
    title = models.CharField(max_length=300)
    body = models.TextField(blank=True)
    metadata = models.JSONField(default=dict)
    is_read = models.BooleanField(default=False)

    class Meta:
        db_table = "notifications"
        ordering = ["-created_at"]
