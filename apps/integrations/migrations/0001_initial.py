from django.db import migrations, models
import django.db.models.deletion
import uuid


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("users", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Repository",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("github_repo_id", models.CharField(max_length=50, unique=True)),
                ("full_name", models.CharField(db_index=True, max_length=300)),
                ("name", models.CharField(max_length=200)),
                ("description", models.TextField(blank=True)),
                ("url", models.URLField()),
                ("default_branch", models.CharField(default="main", max_length=200)),
                ("language", models.CharField(blank=True, max_length=100)),
                ("is_private", models.BooleanField(default=False)),
                ("last_synced_at", models.DateTimeField(blank=True, null=True)),
                ("webhook_secret", models.CharField(blank=True, max_length=200)),
                ("is_active", models.BooleanField(default=True)),
                ("org", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="repositories", to="users.organization")),
                ("owner", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="repositories", to="users.user")),
            ],
            options={"db_table": "repositories", "verbose_name_plural": "repositories"},
        ),
        migrations.CreateModel(
            name="Commit",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("sha", models.CharField(db_index=True, max_length=40)),
                ("message", models.TextField()),
                ("author_name", models.CharField(max_length=200)),
                ("author_email", models.CharField(max_length=254)),
                ("committed_at", models.DateTimeField(db_index=True)),
                ("additions", models.IntegerField(default=0)),
                ("deletions", models.IntegerField(default=0)),
                ("files_changed", models.IntegerField(default=0)),
                ("url", models.URLField(blank=True)),
                ("repository", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="commits", to="integrations.repository")),
                ("author", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="commits", to="users.user")),
            ],
            options={"db_table": "commits", "ordering": ["-committed_at"]},
        ),
        migrations.AddConstraint(
            model_name="commit",
            constraint=models.UniqueConstraint(fields=["repository", "sha"], name="unique_repo_sha"),
        ),
        migrations.CreateModel(
            name="PullRequest",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("github_pr_id", models.IntegerField(db_index=True)),
                ("number", models.IntegerField()),
                ("title", models.CharField(max_length=500)),
                ("body", models.TextField(blank=True)),
                ("state", models.CharField(choices=[("open","Open"),("closed","Closed"),("merged","Merged")], db_index=True, default="open", max_length=20)),
                ("head_branch", models.CharField(max_length=300)),
                ("base_branch", models.CharField(max_length=300)),
                ("opened_at", models.DateTimeField()),
                ("closed_at", models.DateTimeField(blank=True, null=True)),
                ("merged_at", models.DateTimeField(blank=True, null=True)),
                ("additions", models.IntegerField(default=0)),
                ("deletions", models.IntegerField(default=0)),
                ("changed_files", models.IntegerField(default=0)),
                ("commits_count", models.IntegerField(default=0)),
                ("review_comments_count", models.IntegerField(default=0)),
                ("url", models.URLField(blank=True)),
                ("repository", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="pull_requests", to="integrations.repository")),
                ("author", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="pull_requests", to="users.user")),
            ],
            options={"db_table": "pull_requests", "ordering": ["-opened_at"]},
        ),
        migrations.AddConstraint(
            model_name="pullrequest",
            constraint=models.UniqueConstraint(fields=["repository", "number"], name="unique_repo_pr_number"),
        ),
        migrations.CreateModel(
            name="CIRun",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("provider", models.CharField(choices=[("github_actions","GitHub Actions"),("jenkins","Jenkins")], max_length=30)),
                ("external_id", models.CharField(db_index=True, max_length=200)),
                ("name", models.CharField(max_length=300)),
                ("branch", models.CharField(blank=True, max_length=300)),
                ("commit_sha", models.CharField(blank=True, max_length=40)),
                ("status", models.CharField(choices=[
                    ("queued","Queued"),("in_progress","In Progress"),
                    ("success","Success"),("failure","Failure"),
                    ("cancelled","Cancelled"),("skipped","Skipped"),
                ], db_index=True, max_length=20)),
                ("started_at", models.DateTimeField(blank=True, null=True)),
                ("finished_at", models.DateTimeField(blank=True, null=True)),
                ("url", models.URLField(blank=True)),
                ("repository", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="ci_runs", to="integrations.repository")),
                ("triggered_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="ci_runs", to="users.user")),
            ],
            options={"db_table": "ci_runs", "ordering": ["-started_at"]},
        ),
        migrations.AddConstraint(
            model_name="cirun",
            constraint=models.UniqueConstraint(fields=["provider", "external_id"], name="unique_provider_external_id"),
        ),
    ]
