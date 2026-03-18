from django.db import migrations, models
import django.db.models.deletion
import uuid


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("users", "0001_initial"),
        ("integrations", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="DeveloperMetricSnapshot",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("date", models.DateField(db_index=True)),
                ("commits_count", models.IntegerField(default=0)),
                ("lines_added", models.IntegerField(default=0)),
                ("lines_deleted", models.IntegerField(default=0)),
                ("files_changed", models.IntegerField(default=0)),
                ("prs_opened", models.IntegerField(default=0)),
                ("prs_merged", models.IntegerField(default=0)),
                ("prs_reviewed", models.IntegerField(default=0)),
                ("avg_pr_cycle_time_hours", models.FloatField(blank=True, null=True)),
                ("ci_runs_triggered", models.IntegerField(default=0)),
                ("ci_success_rate", models.FloatField(blank=True, null=True)),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="metric_snapshots", to="users.user")),
                ("repository", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="metric_snapshots", to="integrations.repository")),
            ],
            options={"db_table": "developer_metric_snapshots", "ordering": ["-date"],
                     "unique_together": {("user", "repository", "date")}},
        ),
        migrations.CreateModel(
            name="TeamMetricSnapshot",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("date", models.DateField(db_index=True)),
                ("total_commits", models.IntegerField(default=0)),
                ("active_contributors", models.IntegerField(default=0)),
                ("prs_opened", models.IntegerField(default=0)),
                ("prs_merged", models.IntegerField(default=0)),
                ("avg_pr_cycle_time_hours", models.FloatField(blank=True, null=True)),
                ("ci_success_rate", models.FloatField(blank=True, null=True)),
                ("deployment_frequency", models.FloatField(blank=True, null=True)),
                ("org", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="metric_snapshots", to="users.organization")),
            ],
            options={"db_table": "team_metric_snapshots", "ordering": ["-date"],
                     "unique_together": {("org", "date")}},
        ),
    ]
