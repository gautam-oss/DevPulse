"""
Celery tasks for syncing GitHub and Jenkins data.
All tasks are idempotent — safe to retry.
"""
import logging
import datetime as dt
from celery import shared_task
from django.utils import timezone as dj_timezone

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3},
    retry_backoff=True,
    name="integrations.sync_repository",
)
def sync_repository(self, repository_id: str, user_id: str) -> dict:
    """Full sync: commits, PRs, and CI runs for a single repo."""
    from apps.integrations.models import Repository
    from apps.users.models import User
    from apps.integrations.github.client import GitHubClient

    repo = Repository.objects.get(id=repository_id)
    user = User.objects.get(id=user_id)

    if not user.github_access_token:
        raise ValueError(f"User {user_id} has no GitHub token")

    client = GitHubClient(user.github_access_token)
    results = {}

    results["commits"] = _sync_commits(client, repo)
    results["pull_requests"] = _sync_pull_requests(client, repo, user)
    results["ci_runs"] = _sync_github_actions(client, repo, user)

    repo.last_synced_at = dj_timezone.now()
    repo.save(update_fields=["last_synced_at"])

    logger.info("Synced repo %s: %s", repo.full_name, results)
    return results


def _sync_commits(client, repo) -> int:
    from apps.integrations.models import Commit
    from apps.users.models import User

    since = repo.last_synced_at.isoformat() if repo.last_synced_at else None
    count = 0

    for page in client.list_commits(repo.full_name, since=since):
        for raw in page:
            detail = client.get_commit(repo.full_name, raw["sha"])
            stats = detail.get("stats", {})

            author_email = (raw.get("commit", {}).get("author") or {}).get("email", "")
            author = User.objects.filter(email=author_email).first()

            Commit.objects.update_or_create(
                repository=repo,
                sha=raw["sha"],
                defaults={
                    "author": author,
                    "message": raw["commit"]["message"],
                    "author_name": (raw.get("commit", {}).get("author") or {}).get("name", ""),
                    "author_email": author_email,
                    "committed_at": (raw.get("commit", {}).get("author") or {}).get("date"),
                    "additions": stats.get("additions", 0),
                    "deletions": stats.get("deletions", 0),
                    "files_changed": len(detail.get("files", [])),
                    "url": raw.get("html_url", ""),
                },
            )
            count += 1

    return count


def _sync_pull_requests(client, repo, user) -> int:
    from apps.integrations.models import PullRequest
    from apps.users.models import User

    count = 0
    for page in client.list_pull_requests(repo.full_name, state="all"):
        for raw in page:
            author_login = (raw.get("user") or {}).get("login", "")
            author = User.objects.filter(github_username=author_login).first()

            state = raw["state"]
            if raw.get("merged_at"):
                state = PullRequest.State.MERGED

            PullRequest.objects.update_or_create(
                repository=repo,
                number=raw["number"],
                defaults={
                    "github_pr_id": raw["id"],
                    "author": author,
                    "title": raw["title"],
                    "body": raw.get("body") or "",
                    "state": state,
                    "head_branch": raw["head"]["ref"],
                    "base_branch": raw["base"]["ref"],
                    "opened_at": raw["created_at"],
                    "closed_at": raw.get("closed_at"),
                    "merged_at": raw.get("merged_at"),
                    "additions": raw.get("additions", 0),
                    "deletions": raw.get("deletions", 0),
                    "changed_files": raw.get("changed_files", 0),
                    "commits_count": raw.get("commits", 0),
                    "review_comments_count": raw.get("review_comments", 0),
                    "url": raw.get("html_url", ""),
                },
            )
            count += 1

    return count


def _sync_github_actions(client, repo, user) -> int:
    from apps.integrations.models import CIRun
    from apps.users.models import User

    count = 0
    for page in client.list_workflow_runs(repo.full_name):
        for raw in page:
            actor_login = (raw.get("actor") or {}).get("login", "")
            triggered_by = User.objects.filter(github_username=actor_login).first()

            status_map = {
                "completed": raw.get("conclusion", "failure"),
                "in_progress": "in_progress",
                "queued": "queued",
            }
            status = status_map.get(raw["status"], raw["status"])

            CIRun.objects.update_or_create(
                provider=CIRun.Provider.GITHUB_ACTIONS,
                external_id=str(raw["id"]),
                defaults={
                    "repository": repo,
                    "triggered_by": triggered_by,
                    "name": raw["name"],
                    "branch": raw.get("head_branch", ""),
                    "commit_sha": raw.get("head_sha", ""),
                    "status": status,
                    "started_at": raw.get("run_started_at"),
                    "finished_at": raw.get("updated_at") if raw["status"] == "completed" else None,
                    "url": raw.get("html_url", ""),
                },
            )
            count += 1

    return count


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3},
    retry_backoff=True,
    name="integrations.sync_jenkins",
)
def sync_jenkins(self) -> dict:
    """Sync all Jenkins jobs and builds."""
    from apps.integrations.jenkins.client import JenkinsClient
    from apps.integrations.models import CIRun, Repository

    client = JenkinsClient()
    jobs = client.get_jobs()
    count = 0

    for job in jobs:
        builds = client.get_builds(job["name"])
        for build in builds:
            result = (build.get("result") or "in_progress").lower()
            if result == "null":
                result = "in_progress"

            ts = build.get("timestamp", 0)
            started_at = dt.datetime.fromtimestamp(ts / 1000, tz=dt.timezone.utc) if ts else None
            duration_ms = build.get("duration", 0)
            finished_at = (
                dt.datetime.fromtimestamp((ts + duration_ms) / 1000, tz=dt.timezone.utc)
                if ts and duration_ms
                else None
            )

            CIRun.objects.update_or_create(
                provider=CIRun.Provider.JENKINS,
                external_id=f"{job['name']}-{build['number']}",
                defaults={
                    "name": job["name"],
                    "status": result,
                    "started_at": started_at,
                    "finished_at": finished_at,
                    "url": build.get("url", ""),
                },
            )
            count += 1

    return {"jenkins_builds_synced": count}


@shared_task(name="integrations.sync_all_repos")
def sync_all_repos() -> None:
    """Scheduled beat task — queues a sync for every active repo."""
    from apps.integrations.models import Repository
    from apps.users.models import User

    repos = Repository.objects.filter(is_active=True).select_related("owner")
    for repo in repos:
        if repo.owner and repo.owner.github_access_token:
            sync_repository.delay(str(repo.id), str(repo.owner.id))
