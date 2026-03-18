from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import Organization
from .serializers import UserSerializer, OrganizationSerializer


class MeView(generics.RetrieveUpdateAPIView):
    """Authenticated user's own profile."""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class OrganizationListView(generics.ListAPIView):
    """Orgs the current user belongs to."""
    serializer_class = OrganizationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Organization.objects.filter(
            members=self.request.user
        ).order_by("name")
