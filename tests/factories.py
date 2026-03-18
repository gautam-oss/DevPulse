"""Factory Boy factories for test data generation."""
import factory
import datetime as dt
from factory.django import DjangoModelFactory
from faker import Faker

fake = Faker()


class UserFactory(DjangoModelFactory):
    class Meta:
        model = "users.User"

    username = factory.LazyFunction(lambda: fake.user_name())
    email = factory.LazyFunction(lambda: fake.email())
    github_username = factory.LazyAttribute(lambda o: o.username)
    github_id = factory.LazyFunction(lambda: str(fake.random_int(100000, 999999)))
    is_active = True


class OrganizationFactory(DjangoModelFactory):
    class Meta:
        model = "users.Organization"

    name = factory.LazyFunction(lambda: fake.company())
    slug = factory.LazyAttribute(lambda o: o.name.lower().replace(" ", "-")[:50])
    github_org_id = factory.LazyFunction(lambda: str(fake.random_int(100000, 999999)))


class RepositoryFactory(DjangoModelFactory):
    class Meta:
        model = "integrations.Repository"

    owner = factory.SubFactory(UserFactory)
    github_repo_id = factory.LazyFunction(lambda: str(fake.random_int(100000, 999999)))
    full_name = factory.LazyFunction(lambda: f"{fake.user_name()}/{fake.slug()}")
    name = factory.LazyFunction(lambda: fake.slug())
    url = factory.LazyFunction(lambda: fake.url())
    is_active = True


class CommitFactory(DjangoModelFactory):
    class Meta:
        model = "integrations.Commit"

    repository = factory.SubFactory(RepositoryFactory)
    author = factory.SubFactory(UserFactory)
    sha = factory.LazyFunction(lambda: fake.sha1())
    message = factory.LazyFunction(lambda: fake.sentence())
    author_name = factory.LazyFunction(lambda: fake.name())
    author_email = factory.LazyFunction(lambda: fake.email())
    committed_at = factory.LazyFunction(lambda: fake.date_time_this_year(tzinfo=dt.timezone.utc))
    additions = factory.LazyFunction(lambda: fake.random_int(0, 500))
    deletions = factory.LazyFunction(lambda: fake.random_int(0, 200))
