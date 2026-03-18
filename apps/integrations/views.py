from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Repository, Commit, PullRequest, CIRun
from .serializers import RepositorySerializer, CommitSerializer, PullRequestSerializer, CIRunSerializer


class RepositoryListView(generics.ListCreateAPIView):
    serializer_class = RepositorySerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["language", "is_private", "is_active"]
    search_fields = ["full_name", "name", "description"]

    def get_queryset(self):
        return Repository.objects.filter(
            owner=self.request.user
        ).order_by("-updated_at")


class RepositoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = RepositorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Repository.objects.filter(owner=self.request.user)


class RepositorySyncView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        repo = generics.get_object_or_404(Repository, pk=pk, owner=request.user)
        from .tasks import sync_repository
        task = sync_repository.delay(str(repo.id), str(request.user.id))
        return Response({"task_id": task.id, "status": "queued"}, status=status.HTTP_202_ACCEPTED)


class CommitListView(generics.ListAPIView):
    serializer_class = CommitSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["author"]
    ordering_fields = ["committed_at", "additions", "deletions"]

    def get_queryset(self):
        repo = generics.get_object_or_404(Repository, pk=self.kwargs["pk"], owner=self.request.user)
        return Commit.objects.filter(repository=repo).select_related("author")


class PullRequestListView(generics.ListAPIView):
    serializer_class = PullRequestSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["state", "author"]
    ordering_fields = ["opened_at", "merged_at", "cycle_time_hours"]

    def get_queryset(self):
        repo = generics.get_object_or_404(Repository, pk=self.kwargs["pk"], owner=self.request.user)
        return PullRequest.objects.filter(repository=repo).select_related("author")


class CIRunListView(generics.ListAPIView):
    serializer_class = CIRunSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["provider", "status", "branch"]
    ordering_fields = ["started_at", "duration_seconds"]

    def get_queryset(self):
        repo = generics.get_object_or_404(Repository, pk=self.kwargs["pk"], owner=self.request.user)
        return CIRun.objects.filter(repository=repo)
