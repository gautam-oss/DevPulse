"""Jenkins REST API client."""
import logging
import httpx
from django.conf import settings

logger = logging.getLogger(__name__)


class JenkinsClient:
    def __init__(
        self,
        base_url: str | None = None,
        username: str | None = None,
        api_token: str | None = None,
    ) -> None:
        self._base_url = (base_url or settings.JENKINS_BASE_URL).rstrip("/")
        self._auth = (
            username or settings.JENKINS_USERNAME,
            api_token or settings.JENKINS_API_TOKEN,
        )

    def _get(self, path: str, params: dict | None = None) -> dict:
        url = f"{self._base_url}{path}"
        with httpx.Client(timeout=30, auth=self._auth) as client:
            response = client.get(url, params={"tree": "jobs[name,url,builds[*]]", **(params or {})})
            response.raise_for_status()
            return response.json()

    def get_jobs(self) -> list[dict]:
        data = self._get("/api/json")
        return data.get("jobs", [])

    def get_builds(self, job_name: str) -> list[dict]:
        data = self._get(f"/job/{job_name}/api/json", {"tree": "builds[number,result,timestamp,duration,url]"})
        return data.get("builds", [])

    def get_build_detail(self, job_name: str, build_number: int) -> dict:
        return self._get(f"/job/{job_name}/{build_number}/api/json")
