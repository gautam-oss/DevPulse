from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    """Object-level: only the owner can access."""
    def has_object_permission(self, request, view, obj):
        return getattr(obj, "user", None) == request.user


class IsOrgMember(BasePermission):
    """User must belong to the org attached to this object."""
    def has_object_permission(self, request, view, obj):
        org = getattr(obj, "org", None)
        if org is None:
            return False
        return org.members.filter(pk=request.user.pk).exists()
