"""Webhook endpoint tests."""
import hashlib
import hmac
import json
import pytest
from django.urls import reverse
from django.test import Client
from tests.factories import RepositoryFactory, UserFactory


def _sign(body: bytes, secret: str = "test-secret") -> str:
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


@pytest.mark.django_db
class TestGitHubWebhook:
    def test_rejects_invalid_signature(self, client: Client):
        url = reverse("github-webhook")
        response = client.post(
            url,
            data=b'{"action":"opened"}',
            content_type="application/json",
            HTTP_X_HUB_SIGNATURE_256="sha256=badsig",
            HTTP_X_GITHUB_EVENT="pull_request",
        )
        assert response.status_code == 400

    def test_accepts_valid_signature(self, settings, client: Client):
        settings.GITHUB_WEBHOOK_SECRET = "test-secret"
        url = reverse("github-webhook")
        body = json.dumps({"repository": {"id": "999"}, "action": "opened"}).encode()

        response = client.post(
            url,
            data=body,
            content_type="application/json",
            HTTP_X_HUB_SIGNATURE_256=_sign(body),
            HTTP_X_GITHUB_EVENT="pull_request",
        )
        assert response.status_code == 202
