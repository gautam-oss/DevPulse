"""
Raw analytics queries against the integrations models.
These run on-demand (not from snapshots) for drill-down views.
"""
from datetime import date, timedelta
from django.db.models import Count, Sum, Avg, F, Q
from django.db.models.functions import TruncDate, TruncWeek
from apps.integrations.models import Commit, PullRequest, CIRun, Repository


def commit_activity(
    user_id: str,
    repo_ids: list[str] | None = None,
    start: date | None = None,
    end: date | None = None,
):
    """Daily commit counts grouped by date for a user."""
    qs = Commit.objects.filter(author_id=user_id)
    if repo_ids:
        qs = qs.filter(repository_id__in=repo_ids)
    if start:
        qs = qs.filter(committed_at__date__gte=start)
    if end:
        qs = qs.filter(committed_at__date__lte=end)

    return (
        qs.annotate(day=TruncDate("committed_at"))
        .values("day")
        .annotate(
            commits=Count("id"),
            additions=Sum("additions"),
            deletions=Sum("deletions"),
        )
        .order_by("day")
    )


def pr_throughput(
    user_id: str | None = None,
    repo_ids: list[str] | None = None,
    start: date | None = None,
    end: date | None = None,
):
    """PRs opened and merged grouped by week."""
    qs = PullRequest.objects.all()
    if user_id:
        qs = qs.filter(author_id=user_id)
    if repo_ids:
        qs = qs.filter(repository_id__in=repo_ids)
    if start:
        qs = qs.filter(opened_at__date__gte=start)
    if end:
        qs = qs.filter(opened_at__date__lte=end)

    return (
        qs.annotate(week=TruncWeek("opened_at"))
        .values("week")
        .annotate(
            opened=Count("id"),
            merged=Count("id", filter=Q(state="merged")),
            avg_cycle_time=Avg(
                F("merged_at") - F("opened_at"),
                filter=Q(state="merged"),
            ),
        )
        .order_by("week")
    )


def ci_success_rate(
    repo_ids: list[str] | None = None,
    provider: str | None = None,
    start: date | None = None,
    end: date | None = None,
):
    """CI pass/fail ratio grouped by day."""
    qs = CIRun.objects.all()
    if repo_ids:
        qs = qs.filter(repository_id__in=repo_ids)
    if provider:
        qs = qs.filter(provider=provider)
    if start:
        qs = qs.filter(started_at__date__gte=start)
    if end:
        qs = qs.filter(started_at__date__lte=end)

    return (
        qs.annotate(day=TruncDate("started_at"))
        .values("day")
        .annotate(
            total=Count("id"),
            passed=Count("id", filter=Q(status="success")),
            failed=Count("id", filter=Q(status="failure")),
        )
        .order_by("day")
    )


def leaderboard(org_id: str, start: date, end: date, limit: int = 10):
    """Top contributors by commit count in date range."""
    return (
        Commit.objects.filter(
            repository__org_id=org_id,
            committed_at__date__gte=start,
            committed_at__date__lte=end,
        )
        .values("author_id", "author__github_username", "author__avatar_url")
        .annotate(
            commits=Count("id"),
            additions=Sum("additions"),
            deletions=Sum("deletions"),
        )
        .order_by("-commits")[:limit]
    )
