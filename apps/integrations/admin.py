from django.contrib import admin
from .models import Repository, Commit, PullRequest, CIRun


@admin.register(Repository)
class RepositoryAdmin(admin.ModelAdmin):
    list_display = ["full_name", "language", "is_private", "is_active", "last_synced_at"]
    list_filter = ["is_active", "is_private", "language"]
    search_fields = ["full_name", "name"]
    actions = ["trigger_sync"]

    @admin.action(description="Trigger sync for selected repos")
    def trigger_sync(self, request, queryset):
        from apps.integrations.tasks import sync_repository
        for repo in queryset.select_related("owner"):
            if repo.owner:
                sync_repository.delay(str(repo.id), str(repo.owner.id))
        self.message_user(request, f"Queued sync for {queryset.count()} repos.")


@admin.register(Commit)
class CommitAdmin(admin.ModelAdmin):
    list_display = ["sha", "repository", "author_name", "committed_at", "additions", "deletions"]
    search_fields = ["sha", "message", "author_name"]
    list_filter = ["repository"]


@admin.register(PullRequest)
class PullRequestAdmin(admin.ModelAdmin):
    list_display = ["number", "title", "repository", "state", "opened_at", "merged_at"]
    list_filter = ["state", "repository"]
    search_fields = ["title", "number"]


@admin.register(CIRun)
class CIRunAdmin(admin.ModelAdmin):
    list_display = ["name", "provider", "status", "branch", "started_at", "duration_seconds"]
    list_filter = ["provider", "status"]
