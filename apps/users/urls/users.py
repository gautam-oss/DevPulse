from django.urls import path
from apps.users import views

urlpatterns = [
    path("me/", views.MeView.as_view(), name="me"),
    path("orgs/", views.OrganizationListView.as_view(), name="org-list"),
]
