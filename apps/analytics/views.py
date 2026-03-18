from datetime import date, timedelta
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from . import queries
from .serializers import (
    CommitActivitySerializer,
    PRThroughputSerializer,
    CISuccessRateSerializer,
    LeaderboardSerializer,
)


def _date_params(request):
    end = date.fromisoformat(request.query_params.get("end", date.today().isoformat()))
    start = date.fromisoformat(
        request.query_params.get("start", (end - timedelta(days=29)).isoformat())
    )
    return start, end


class CommitActivityView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        start, end = _date_params(request)
        repo_ids = request.query_params.getlist("repo")
        data = queries.commit_activity(
            user_id=str(request.user.id),
            repo_ids=repo_ids or None,
            start=start,
            end=end,
        )
        return Response(CommitActivitySerializer(data, many=True).data)


class PRThroughputView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        start, end = _date_params(request)
        repo_ids = request.query_params.getlist("repo")
        data = queries.pr_throughput(
            user_id=str(request.user.id),
            repo_ids=repo_ids or None,
            start=start,
            end=end,
        )
        return Response(PRThroughputSerializer(data, many=True).data)


class CISuccessRateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        start, end = _date_params(request)
        repo_ids = request.query_params.getlist("repo")
        provider = request.query_params.get("provider")
        data = queries.ci_success_rate(
            repo_ids=repo_ids or None,
            provider=provider,
            start=start,
            end=end,
        )
        return Response(CISuccessRateSerializer(data, many=True).data)


class LeaderboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org_id = request.query_params.get("org")
        if not org_id:
            return Response({"detail": "org query param required."}, status=400)
        start, end = _date_params(request)
        data = queries.leaderboard(org_id=org_id, start=start, end=end)
        return Response(LeaderboardSerializer(data, many=True).data)
