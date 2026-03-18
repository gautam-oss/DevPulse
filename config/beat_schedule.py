"""
Celery beat periodic task schedule.
Loaded in settings/base.py via CELERY_BEAT_SCHEDULE.
Add this import to base.py: from config.beat_schedule import CELERY_BEAT_SCHEDULE
"""
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    # Sync all active repos every 30 minutes
    "sync-all-repos-every-30min": {
        "task": "integrations.sync_all_repos",
        "schedule": crontab(minute="*/30"),
    },
    # Sync Jenkins builds every 15 minutes
    "sync-jenkins-every-15min": {
        "task": "integrations.sync_jenkins",
        "schedule": crontab(minute="*/15"),
    },
    # Compute daily metric snapshots at 1am UTC
    "compute-daily-snapshots": {
        "task": "analytics.compute_daily_snapshots",
        "schedule": crontab(hour=1, minute=0),
    },
    # Send weekly digest notifications every Monday 8am UTC
    "weekly-digest": {
        "task": "notifications.send_weekly_digest",
        "schedule": crontab(hour=8, minute=0, day_of_week="monday"),
    },
}
