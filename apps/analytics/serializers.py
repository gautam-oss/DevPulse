from rest_framework import serializers
from .models import DeveloperMetricSnapshot, TeamMetricSnapshot


class CommitActivitySerializer(serializers.Serializer):
    day = serializers.DateField()
    commits = serializers.IntegerField()
    additions = serializers.IntegerField()
    deletions = serializers.IntegerField()


class PRThroughputSerializer(serializers.Serializer):
    week = serializers.DateTimeField()
    opened = serializers.IntegerField()
    merged = serializers.IntegerField()
    avg_cycle_time = serializers.DurationField(allow_null=True)


class CISuccessRateSerializer(serializers.Serializer):
    day = serializers.DateField()
    total = serializers.IntegerField()
    passed = serializers.IntegerField()
    failed = serializers.IntegerField()
    success_rate = serializers.SerializerMethodField()

    def get_success_rate(self, obj):
        if obj["total"] == 0:
            return None
        return round(obj["passed"] / obj["total"], 4)


class LeaderboardSerializer(serializers.Serializer):
    author_id = serializers.UUIDField()
    author__github_username = serializers.CharField()
    author__avatar_url = serializers.URLField()
    commits = serializers.IntegerField()
    additions = serializers.IntegerField()
    deletions = serializers.IntegerField()


class DeveloperMetricSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeveloperMetricSnapshot
        fields = "__all__"
