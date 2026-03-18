"""Notification delivery tasks."""
import logging
from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task(name="notifications.send_weekly_digest")
def send_weekly_digest() -> dict:
    """
    Build and deliver weekly activity digest for every active user.
    Stubbed — plug in your email/Slack delivery logic here.
    """
    from apps.users.models import User
    from apps.notifications.models import Notification

    users = User.objects.filter(is_active=True)
    count = 0
    for user in users:
        Notification.objects.create(
            user=user,
            kind=Notification.Kind.WEEKLY_DIGEST,
            title="Your weekly DevPulse digest is ready",
            body="Check your dashboard for last week's activity summary.",
        )
        count += 1

    logger.info("Weekly digest notifications created for %d users", count)
    return {"notified": count}


@shared_task(name="notifications.notify_ci_failure")
def notify_ci_failure(ci_run_id: str) -> None:
    """Triggered by webhook when a CI run fails."""
    from apps.integrations.models import CIRun
    from apps.notifications.models import Notification

    try:
        run = CIRun.objects.select_related("triggered_by", "repository").get(id=ci_run_id)
    except CIRun.DoesNotExist:
        logger.warning("CIRun %s not found for failure notification", ci_run_id)
        return

    if not run.triggered_by:
        return

    Notification.objects.create(
        user=run.triggered_by,
        kind=Notification.Kind.CI_FAILURE,
        title=f"CI failed: {run.name}",
        body=f"Pipeline '{run.name}' failed on branch '{run.branch}' in {run.repository.full_name}.",
        metadata={"ci_run_id": str(run.id), "url": run.url},
    )
