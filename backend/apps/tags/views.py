from rest_framework import generics, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend

from .models import Tag
from .serializers import TagSerializer

from apps.core.permissions import HasRavandRole


class TagListCreateView(generics.ListCreateAPIView):
    required_roles = ['Administrator', 'Content Manager', 'Product Manager']
    """
    List all tags
    Create new tag
    """

    queryset = Tag.objects.all()

    serializer_class = TagSerializer

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    search_fields = [
        "name",
        "slug",
    ]

    ordering_fields = [
        "name",
        "created_at",
    ]

    ordering = [
        "name",
    ]

    def get_permissions(self):

        if self.request.method == "GET":
            return [permissions.AllowAny()]

        return [HasRavandRole()]


class TagDetailView(generics.RetrieveUpdateDestroyAPIView):
    required_roles = ['Administrator', 'Content Manager', 'Product Manager']
    """
    Retrieve
    Update
    Delete tag
    """

    queryset = Tag.objects.all()

    serializer_class = TagSerializer

    lookup_field = "id"
    lookup_url_kwarg = "pk"

    def get_permissions(self):

        if self.request.method == "GET":
            return [permissions.AllowAny()]

        return [HasRavandRole()]
