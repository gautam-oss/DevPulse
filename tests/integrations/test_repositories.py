"""Repository API tests."""
import pytest
from django.urls import reverse
from tests.factories import RepositoryFactory


@pytest.mark.django_db
class TestRepositoryList:
    def test_returns_only_own_repos(self, auth_client, user):
        own = RepositoryFactory(owner=user)
        other = RepositoryFactory()

        url = reverse("repo-list")
        response = auth_client.get(url)

        assert response.status_code == 200
        ids = [r["id"] for r in response.data["results"]]
        assert str(own.id) in ids
        assert str(other.id) not in ids

    def test_requires_auth(self, api_client):
        url = reverse("repo-list")
        response = api_client.get(url)
        assert response.status_code == 401
