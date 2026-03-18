"""Analytics query tests."""
import pytest
import datetime as dt
from datetime import date, timedelta
from tests.factories import UserFactory, RepositoryFactory, CommitFactory
from apps.analytics.queries import commit_activity


@pytest.mark.django_db
class TestCommitActivity:
    def test_returns_daily_counts(self):
        user = UserFactory()
        repo = RepositoryFactory(owner=user)

        today = date.today()
        CommitFactory.create_batch(
            3, author=user, repository=repo,
            committed_at=dt.datetime.combine(today, dt.time(10, 0), tzinfo=dt.timezone.utc),
        )
        CommitFactory.create_batch(
            2, author=user, repository=repo,
            committed_at=dt.datetime.combine(today - timedelta(days=1), dt.time(10, 0), tzinfo=dt.timezone.utc),
        )

        result = list(commit_activity(
            user_id=str(user.id),
            start=today - timedelta(days=7),
            end=today,
        ))

        days = {r["day"]: r["commits"] for r in result}
        assert days[today] == 3
        assert days[today - timedelta(days=1)] == 2

    def test_filters_by_repo(self):
        user = UserFactory()
        repo_a = RepositoryFactory(owner=user)
        repo_b = RepositoryFactory(owner=user)
        today = date.today()
        ts = dt.datetime.combine(today, dt.time(9, 0), tzinfo=dt.timezone.utc)

        CommitFactory.create_batch(5, author=user, repository=repo_a, committed_at=ts)
        CommitFactory.create_batch(2, author=user, repository=repo_b, committed_at=ts)

        result = list(commit_activity(
            user_id=str(user.id),
            repo_ids=[str(repo_a.id)],
            start=today,
            end=today,
        ))

        assert len(result) == 1
        assert result[0]["commits"] == 5
