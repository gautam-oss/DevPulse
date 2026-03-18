from rest_framework import serializers
from .models import User, Organization, Membership


class UserSerializer(serializers.ModelSerializer):
    display_name = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "display_name",
            "github_username", "avatar_url", "bio", "company", "location",
            "created_at",
        ]
        read_only_fields = ["id", "github_username", "avatar_url", "created_at"]


class MembershipSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Membership
        fields = ["id", "user", "role", "joined_at"]


class OrganizationSerializer(serializers.ModelSerializer):
    member_count = serializers.SerializerMethodField()

    class Meta:
        model = Organization
        fields = ["id", "name", "slug", "avatar_url", "member_count", "created_at"]

    def get_member_count(self, obj):
        return obj.members.count()
