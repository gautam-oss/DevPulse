from django.contrib import admin
from .models import DeveloperMetricSnapshot, TeamMetricSnapshot


@admin.register(DeveloperMetricSnapshot)
class DeveloperMetricSnapshotAdmin(admin.ModelAdmin):
    list_display = [
        "user", "repository", "date",
        "commits_count", "prs_opened", "prs_merged",
        "ci_success_rate",
    ]
    list_filter = ["date", "repository"]
    search_fields = ["user__github_username", "repository__full_name"]
    date_hierarchy = "date"
    ordering = ["-date"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(TeamMetricSnapshot)
class TeamMetricSnapshotAdmin(admin.ModelAdmin):
    list_display = [
        "org", "date",
        "total_commits", "active_contributors",
        "prs_merged", "ci_success_rate", "deployment_frequency",
    ]
    list_filter = ["date", "org"]
    search_fields = ["org__name"]
    date_hierarchy = "date"
    ordering = ["-date"]
    readonly_fields = ["created_at", "updated_at"]
