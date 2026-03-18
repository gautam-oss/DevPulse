"""Performance indexes on high-frequency query columns."""
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("integrations", "0001_initial"),
    ]

    operations = [
        # Commit: frequent lookups by author + date range
        migrations.AddIndex(
            model_name="commit",
            index=models.Index(fields=["author", "committed_at"], name="idx_commit_author_date"),
        ),
        migrations.AddIndex(
            model_name="commit",
            index=models.Index(fields=["repository", "committed_at"], name="idx_commit_repo_date"),
        ),
        # PR: state filtering + merge date analytics
        migrations.AddIndex(
            model_name="pullrequest",
            index=models.Index(fields=["repository", "state", "opened_at"], name="idx_pr_repo_state_date"),
        ),
        migrations.AddIndex(
            model_name="pullrequest",
            index=models.Index(fields=["author", "merged_at"], name="idx_pr_author_merged"),
        ),
        # CIRun: status + provider filtering
        migrations.AddIndex(
            model_name="cirun",
            index=models.Index(fields=["repository", "provider", "started_at"], name="idx_cirun_repo_provider_date"),
        ),
        migrations.AddIndex(
            model_name="cirun",
            index=models.Index(fields=["status", "started_at"], name="idx_cirun_status_date"),
        ),
    ]
