"""Auth endpoint tests."""
import pytest
from django.urls import reverse


@pytest.mark.django_db
class TestMeEndpoint:
    def test_requires_auth(self, api_client):
        url = reverse("me")
        response = api_client.get(url)
        assert response.status_code == 401

    def test_returns_user_data(self, auth_client, user):
        url = reverse("me")
        response = auth_client.get(url)
        assert response.status_code == 200
        assert response.data["github_username"] == user.github_username
