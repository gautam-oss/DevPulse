from rest_framework import serializers
from .models import Repository, Commit, PullRequest, CIRun


class RepositorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Repository
        fields = [
            "id", "full_name", "name", "description", "url",
            "default_branch", "language", "is_private",
            "last_synced_at", "is_active", "created_at",
        ]
        read_only_fields = ["id", "last_synced_at", "created_at"]


class CommitSerializer(serializers.ModelSerializer):
    net_lines = serializers.ReadOnlyField()
    author_display = serializers.SerializerMethodField()

    class Meta:
        model = Commit
        fields = [
            "id", "sha", "message", "author_display",
            "committed_at", "additions", "deletions", "files_changed", "net_lines", "url",
        ]

    def get_author_display(self, obj):
        return obj.author.display_name if obj.author else obj.author_name


class PullRequestSerializer(serializers.ModelSerializer):
    cycle_time_hours = serializers.ReadOnlyField()

    class Meta:
        model = PullRequest
        fields = [
            "id", "number", "title", "state",
            "head_branch", "base_branch",
            "opened_at", "closed_at", "merged_at",
            "additions", "deletions", "changed_files",
            "commits_count", "review_comments_count",
            "cycle_time_hours", "url",
        ]


class CIRunSerializer(serializers.ModelSerializer):
    duration_seconds = serializers.ReadOnlyField()

    class Meta:
        model = CIRun
        fields = [
            "id", "provider", "name", "branch", "commit_sha",
            "status", "started_at", "finished_at", "duration_seconds", "url",
        ]
