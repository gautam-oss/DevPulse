"""Centralised v1 API router."""
from django.urls import include, path

urlpatterns = [
    path("auth/", include("apps.users.urls.auth")),
    path("users/", include("apps.users.urls.users")),
    path("integrations/", include("apps.integrations.urls")),
    path("analytics/", include("apps.analytics.urls")),
    path("notifications/", include("apps.notifications.urls")),
]
