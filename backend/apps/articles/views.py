from rest_framework import generics, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from apps.audit_logs.services import AuditLogService
from apps.core.permissions import HasRavandRole
from .models import Article
from .serializers import ArticleSerializer


class ArticleListView(generics.ListCreateAPIView):
    serializer_class = ArticleSerializer
    queryset = Article.objects.select_related("author").all()
    required_roles = ["Content Admin"]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["status"]
    search_fields = ["title", "excerpt", "content"]
    ordering_fields = ["published_at", "created_at", "title"]
    ordering = ["-published_at"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated or (not user.is_superuser and not user.groups.filter(name__in=["Ravand | Director", "Ravand | Content Admin"]).exists()):
            return qs.filter(status=Article.Status.PUBLISHED)
        return qs

    def get_permissions(self):
        return [permissions.AllowAny()] if self.request.method == "GET" else [HasRavandRole()]

    def perform_create(self, serializer):
        article = serializer.save(author=self.request.user, created_by=self.request.user)
        AuditLogService.log(user=self.request.user, action="CREATE_ARTICLE", resource_type="article", resource_id=article.id, details={"title": article.title}, request=self.request)


class ArticleDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ArticleSerializer
    queryset = Article.objects.select_related("author").all()
    lookup_field = "slug"
    required_roles = ["Content Admin"]

    def get_permissions(self):
        return [permissions.AllowAny()] if self.request.method == "GET" else [HasRavandRole()]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if self.request.method == "GET" and (not user.is_authenticated or (not user.is_superuser and not user.groups.filter(name__in=["Ravand | Director", "Ravand | Content Admin"]).exists())):
            return qs.filter(status=Article.Status.PUBLISHED)
        return qs

    def perform_update(self, serializer):
        article = serializer.save(updated_by=self.request.user)
        AuditLogService.log(user=self.request.user, action="UPDATE_ARTICLE", resource_type="article", resource_id=article.id, details={"title": article.title}, request=self.request)

    def perform_destroy(self, instance):
        AuditLogService.log(user=self.request.user, action="DELETE_ARTICLE", resource_type="article", resource_id=instance.id, details={"title": instance.title}, request=self.request)
        instance.delete()
