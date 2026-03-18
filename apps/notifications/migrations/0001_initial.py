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
            name="Notification",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("kind", models.CharField(choices=[
                    ("ci_failure","CI Failure"),("pr_review_needed","PR Review Needed"),
                    ("deploy_success","Deploy Success"),("weekly_digest","Weekly Digest"),
                ], max_length=50)),
                ("title", models.CharField(max_length=300)),
                ("body", models.TextField(blank=True)),
                ("metadata", models.JSONField(default=dict)),
                ("is_read", models.BooleanField(default=False)),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="notifications", to="users.user")),
            ],
            options={"db_table": "notifications", "ordering": ["-created_at"]},
        ),
    ]
