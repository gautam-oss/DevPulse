from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Organization, Membership


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ["username", "github_username", "email", "is_staff", "created_at"]
    search_fields = ["username", "github_username", "email"]
    readonly_fields = ["github_id", "github_username", "avatar_url", "created_at", "updated_at"]
    fieldsets = BaseUserAdmin.fieldsets + (  # type: ignore[operator]
        ("GitHub", {"fields": ("github_username", "github_id", "avatar_url", "bio", "company", "location")}),
    )


@admin.register(Organization)
class OrgAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "github_org_id", "created_at"]
    search_fields = ["name", "slug"]


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ["user", "org", "role", "joined_at"]
    list_filter = ["role"]
