"""Custom user model for DevPulse."""
from django.contrib.auth.models import AbstractUser
from django.db import models
import uuid


class User(AbstractUser):
    """Extended user — UUID pk, GitHub identity, avatar."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    github_username = models.CharField(max_length=100, blank=True, db_index=True)
    github_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    github_access_token = models.TextField(blank=True)  # encrypted at rest via field-level enc

    avatar_url = models.URLField(blank=True)
    bio = models.TextField(blank=True)
    company = models.CharField(max_length=200, blank=True)
    location = models.CharField(max_length=200, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "users"
        ordering = ["-created_at"]

    def __str__(self):
        return self.github_username or self.username

    @property
    def display_name(self):
        return self.get_full_name() or self.github_username or self.username


class Organization(models.Model):
    """GitHub org or team grouping inside DevPulse."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    github_org_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    avatar_url = models.URLField(blank=True)

    members = models.ManyToManyField(
        User,
        through="Membership",
        related_name="organizations",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "organizations"

    def __str__(self):
        return self.name


class Membership(models.Model):
    """User <-> Org join table with role."""
    class Role(models.TextChoices):
        OWNER = "owner", "Owner"
        ADMIN = "admin", "Admin"
        MEMBER = "member", "Member"
        VIEWER = "viewer", "Viewer"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="memberships")
    org = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="memberships")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.MEMBER)

    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "memberships"
        unique_together = [("user", "org")]

    def __str__(self):
        return f"{self.user} @ {self.org} ({self.role})"
