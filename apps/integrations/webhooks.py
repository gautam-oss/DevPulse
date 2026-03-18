"""
GitHub webhook receiver.
Validates HMAC-SHA256 signature, dispatches to handlers.
"""
import hashlib
import hmac
import json
import logging

from django.conf import settings
from django.http import HttpRequest, HttpResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

logger = logging.getLogger(__name__)


def _verify_signature(request: HttpRequest) -> bool:
    secret = settings.GITHUB_WEBHOOK_SECRET.encode()
    signature = request.headers.get("X-Hub-Signature-256", "")
    expected = "sha256=" + hmac.new(secret, request.body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(signature, expected)


@csrf_exempt
@require_POST
def github_webhook(request: HttpRequest) -> HttpResponse:
    if not _verify_signature(request):
        logger.warning("Invalid webhook signature from %s", request.META.get("REMOTE_ADDR"))
        return HttpResponseBadRequest("Invalid signature")

    event = request.headers.get("X-GitHub-Event", "")
    payload = json.loads(request.body)

    handlers = {
        "push": _handle_push,
        "pull_request": _handle_pull_request,
        "workflow_run": _handle_workflow_run,
    }

    handler = handlers.get(event)
    if handler:
        handler(payload)
    else:
        logger.debug("Unhandled GitHub event: %s", event)

    return HttpResponse(status=202)


def _handle_push(payload: dict) -> None:
    from apps.integrations.models import Repository
    from apps.integrations.tasks import sync_repository
    from apps.users.models import User

    repo_id = str(payload.get("repository", {}).get("id", ""))
    repo = Repository.objects.filter(github_repo_id=repo_id, is_active=True).first()
    if not repo:
        return

    owner = repo.owner
    if owner and owner.github_access_token:
        sync_repository.delay(str(repo.id), str(owner.id))


def _handle_pull_request(payload: dict) -> None:
    from apps.integrations.models import Repository
    from apps.integrations.tasks import sync_repository
    from apps.users.models import User

    repo_id = str(payload.get("repository", {}).get("id", ""))
    repo = Repository.objects.filter(github_repo_id=repo_id, is_active=True).first()
    if not repo or not repo.owner:
        return

    sync_repository.delay(str(repo.id), str(repo.owner.id))


def _handle_workflow_run(payload: dict) -> None:
    from apps.integrations.models import CIRun, Repository

    run = payload.get("workflow_run", {})
    repo_id = str(payload.get("repository", {}).get("id", ""))
    repo = Repository.objects.filter(github_repo_id=repo_id).first()

    status_map = {
        "completed": run.get("conclusion", "failure"),
        "in_progress": "in_progress",
        "queued": "queued",
    }

    CIRun.objects.update_or_create(
        provider=CIRun.Provider.GITHUB_ACTIONS,
        external_id=str(run["id"]),
        defaults={
            "repository": repo,
            "name": run.get("name", ""),
            "branch": run.get("head_branch", ""),
            "commit_sha": run.get("head_sha", ""),
            "status": status_map.get(run.get("status", ""), "in_progress"),
            "started_at": run.get("run_started_at"),
            "finished_at": run.get("updated_at") if run.get("status") == "completed" else None,
            "url": run.get("html_url", ""),
        },
    )
