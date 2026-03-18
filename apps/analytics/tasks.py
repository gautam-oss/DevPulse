"""
Celery tasks for computing pre-aggregated metric snapshots.
Runs nightly via beat — idempotent (update_or_create).
"""
import logging
from datetime import date, timedelta
from celery import shared_task
from django.db.models import Count, Sum, Avg, Q, F

logger = logging.getLogger(__name__)


@shared_task(name="analytics.compute_daily_snapshots")
def compute_daily_snapshots(for_date: str | None = None) -> dict:
    """
    Compute DeveloperMetricSnapshot rows for every (user, repo) pair
    that had activity on `for_date` (defaults to yesterday).
    """
    from apps.integrations.models import Commit, PullRequest, CIRun, Repository
    from apps.analytics.models import DeveloperMetricSnapshot

    target = date.fromisoformat(for_date) if for_date else date.today() - timedelta(days=1)
    created = updated = 0

    # Gather all (user, repo) pairs with commit activity on target date
    pairs = (
        Commit.objects.filter(committed_at__date=target, author__isnull=False)
        .values("author_id", "repository_id")
        .distinct()
    )

    for pair in pairs:
        user_id = pair["author_id"]
        repo_id = pair["repository_id"]

        commit_agg = Commit.objects.filter(
            author_id=user_id, repository_id=repo_id, committed_at__date=target
        ).aggregate(
            count=Count("id"),
            additions=Sum("additions"),
            deletions=Sum("deletions"),
            files=Sum("files_changed"),
        )

        pr_agg = PullRequest.objects.filter(
            author_id=user_id, repository_id=repo_id, opened_at__date=target
        ).aggregate(
            opened=Count("id"),
            merged=Count("id", filter=Q(state="merged")),
        )

        merged_prs = PullRequest.objects.filter(
            author_id=user_id, repository_id=repo_id,
            merged_at__date=target, state="merged",
        )
        avg_cycle = None
        if merged_prs.exists():
            durations = [
                (pr.merged_at - pr.opened_at).total_seconds() / 3600
                for pr in merged_prs
                if pr.merged_at and pr.opened_at
            ]
            avg_cycle = sum(durations) / len(durations) if durations else None

        ci_agg = CIRun.objects.filter(
            triggered_by_id=user_id, repository_id=repo_id,
            started_at__date=target,
        ).aggregate(
            total=Count("id"),
            passed=Count("id", filter=Q(status="success")),
        )
        ci_rate = (
            ci_agg["passed"] / ci_agg["total"]
            if ci_agg["total"] else None
        )

        _, was_created = DeveloperMetricSnapshot.objects.update_or_create(
            user_id=user_id,
            repository_id=repo_id,
            date=target,
            defaults={
                "commits_count": commit_agg["count"] or 0,
                "lines_added": commit_agg["additions"] or 0,
                "lines_deleted": commit_agg["deletions"] or 0,
                "files_changed": commit_agg["files"] or 0,
                "prs_opened": pr_agg["opened"] or 0,
                "prs_merged": pr_agg["merged"] or 0,
                "avg_pr_cycle_time_hours": avg_cycle,
                "ci_runs_triggered": ci_agg["total"] or 0,
                "ci_success_rate": ci_rate,
            },
        )
        if was_created:
            created += 1
        else:
            updated += 1

    logger.info("Snapshots for %s: created=%d updated=%d", target, created, updated)
    return {"date": str(target), "created": created, "updated": updated}
