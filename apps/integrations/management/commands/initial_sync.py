"""
Management command: kick off a full sync for a given GitHub user.

Usage:
    python manage.py initial_sync --username octocat
    python manage.py initial_sync --username octocat --org myorg
"""
import logging
from django.core.management.base import BaseCommand, CommandError
from apps.users.models import User
from apps.integrations.models import Repository
from apps.integrations.github.client import GitHubClient

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Discover and register GitHub repos for a user, then trigger a full sync."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True, help="GitHub username of the DevPulse user")
        parser.add_argument("--org", default=None, help="Limit to repos in this GitHub org")
        parser.add_argument("--dry-run", action="store_true", help="Print repos but don't write to DB")

    def handle(self, *args, **options):
        username = options["username"]
        org = options.get("org")
        dry_run = options["dry_run"]

        try:
            user = User.objects.get(github_username=username)
        except User.DoesNotExist:
            raise CommandError(f"No DevPulse user with github_username='{username}'")

        if not user.github_access_token:
            raise CommandError(f"User '{username}' has no GitHub access token stored.")

        client = GitHubClient(user.github_access_token)
        self.stdout.write(f"Fetching repos for {username} (org={org or 'all'})...")

        registered = 0
        queued = 0

        for page in client.list_repos(org=org):
            for raw in page:
                full_name = raw["full_name"]

                if dry_run:
                    self.stdout.write(f"  [dry-run] {full_name}")
                    continue

                repo, created = Repository.objects.update_or_create(
                    github_repo_id=str(raw["id"]),
                    defaults={
                        "owner": user,
                        "full_name": full_name,
                        "name": raw["name"],
                        "description": raw.get("description") or "",
                        "url": raw.get("html_url", ""),
                        "default_branch": raw.get("default_branch", "main"),
                        "language": raw.get("language") or "",
                        "is_private": raw.get("private", False),
                        "is_active": True,
                    },
                )
                registered += 1
                label = "created" if created else "updated"
                self.stdout.write(f"  {label}: {full_name}")

                # Queue async sync
                from apps.integrations.tasks import sync_repository
                sync_repository.delay(str(repo.id), str(user.id))
                queued += 1

        if dry_run:
            self.stdout.write(self.style.WARNING("Dry run — no changes written."))
        else:
            self.stdout.write(self.style.SUCCESS(
                f"\nDone. {registered} repos registered, {queued} sync tasks queued."
            ))
