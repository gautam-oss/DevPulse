from django.urls import path
from . import views

urlpatterns = [
    path("commits/", views.CommitActivityView.as_view(), name="analytics-commits"),
    path("pull-requests/", views.PRThroughputView.as_view(), name="analytics-prs"),
    path("ci/", views.CISuccessRateView.as_view(), name="analytics-ci"),
    path("leaderboard/", views.LeaderboardView.as_view(), name="analytics-leaderboard"),
]
