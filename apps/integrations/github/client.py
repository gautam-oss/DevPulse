"""
GitHub API v4 (GraphQL) + v3 (REST) client wrapper.
Instantiated per-user with their OAuth token.
"""
import logging
from typing import Any, Generator
import httpx
from django.conf import settings

logger = logging.getLogger(__name__)

GRAPHQL_URL = "https://api.github.com/graphql"
REST_BASE = "https://api.github.com"


class GitHubClient:
    def __init__(self, access_token: str) -> None:
        self._token = access_token
        self._headers = {
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    # ------------------------------------------------------------------ #
    # GraphQL                                                              #
    # ------------------------------------------------------------------ #

    def graphql(self, query: str, variables: dict | None = None) -> dict:
        with httpx.Client(timeout=30) as client:
            response = client.post(
                GRAPHQL_URL,
                json={"query": query, "variables": variables or {}},
                headers=self._headers,
            )
            response.raise_for_status()
            payload = response.json()
            if "errors" in payload:
                logger.error("GitHub GraphQL errors: %s", payload["errors"])
                raise ValueError(f"GitHub GraphQL error: {payload['errors']}")
            return payload["data"]

    # ------------------------------------------------------------------ #
    # REST helpers                                                         #
    # ------------------------------------------------------------------ #

    def get(self, path: str, params: dict | None = None) -> Any:
        with httpx.Client(timeout=30) as client:
            response = client.get(
                f"{REST_BASE}{path}",
                headers=self._headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()

    def paginate(self, path: str, params: dict | None = None) -> Generator[list, None, None]:
        """Yield pages of results, following Link: header pagination."""
        params = {**(params or {}), "per_page": 100}
        url = f"{REST_BASE}{path}"
        with httpx.Client(timeout=30) as client:
            while url:
                response = client.get(url, headers=self._headers, params=params)
                response.raise_for_status()
                yield response.json()
                url = self._next_link(response.headers.get("Link", ""))
                params = {}  # params are baked into next URL

    @staticmethod
    def _next_link(link_header: str) -> str | None:
        for part in link_header.split(","):
            url_part, *rels = part.strip().split(";")
            if any('rel="next"' in r for r in rels):
                return url_part.strip().strip("<>")
        return None

    # ------------------------------------------------------------------ #
    # Domain methods                                                       #
    # ------------------------------------------------------------------ #

    def get_authenticated_user(self) -> dict:
        return self.get("/user")

    def list_repos(self, org: str | None = None) -> Generator[list, None, None]:
        path = f"/orgs/{org}/repos" if org else "/user/repos"
        yield from self.paginate(path, {"type": "all", "sort": "updated"})

    def list_commits(self, repo_full_name: str, since: str | None = None) -> Generator[list, None, None]:
        params = {"since": since} if since else {}
        yield from self.paginate(f"/repos/{repo_full_name}/commits", params)

    def get_commit(self, repo_full_name: str, sha: str) -> dict:
        return self.get(f"/repos/{repo_full_name}/commits/{sha}")

    def list_pull_requests(self, repo_full_name: str, state: str = "all") -> Generator[list, None, None]:
        yield from self.paginate(
            f"/repos/{repo_full_name}/pulls",
            {"state": state, "sort": "updated"},
        )

    def list_workflow_runs(self, repo_full_name: str) -> Generator[list, None, None]:
        for page in self.paginate(f"/repos/{repo_full_name}/actions/runs"):
            yield page.get("workflow_runs", page)
