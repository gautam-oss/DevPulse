from django.urls import path
from . import views, webhooks

urlpatterns = [
    path("repositories/", views.RepositoryListView.as_view(), name="repo-list"),
    path("repositories/<uuid:pk>/", views.RepositoryDetailView.as_view(), name="repo-detail"),
    path("repositories/<uuid:pk>/sync/", views.RepositorySyncView.as_view(), name="repo-sync"),
    path("repositories/<uuid:pk>/commits/", views.CommitListView.as_view(), name="commit-list"),
    path("repositories/<uuid:pk>/pull-requests/", views.PullRequestListView.as_view(), name="pr-list"),
    path("repositories/<uuid:pk>/ci-runs/", views.CIRunListView.as_view(), name="ci-run-list"),
    path("webhooks/github/", webhooks.github_webhook, name="github-webhook"),
]
