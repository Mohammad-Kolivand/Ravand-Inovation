from rest_framework import generics, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend

from .models import Product

from .serializers import (
    ProductListSerializer,
    ProductDetailSerializer,
    ProductCreateUpdateSerializer,
)

from apps.core.permissions import HasRavandRole
from apps.core.permissions.publication import PublishedPublicReadMixin
from apps.audit_logs.services import AuditLogService


class ProductListCreateView(PublishedPublicReadMixin, generics.ListCreateAPIView):

    required_roles = ['Administrator', 'Product Manager']
    queryset = Product.objects.prefetch_related("tags")

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "status",
        "tags",
    ]

    search_fields = [
        "title",
        "short_description",
        "full_description",
    ]

    ordering_fields = [
        "created_at",
        "title",
    ]

    ordering = [
        "-created_at",
    ]


    def get_serializer_class(self):

        if self.request.method == "POST":
            return ProductCreateUpdateSerializer

        return ProductListSerializer


    def get_permissions(self):

        if self.request.method == "GET":
            return [permissions.AllowAny()]

        return [HasRavandRole()]


    def perform_create(self, serializer):

        product = serializer.save(
            created_by=self.request.user
        )

        AuditLogService.log(
            user=self.request.user,
            action="CREATE_PRODUCT",
            resource_type="product",
            resource_id=product.id,
            details={
                "title": product.title
            },
            request=self.request,
        )



class ProductDetailView(PublishedPublicReadMixin, generics.RetrieveUpdateDestroyAPIView):

    required_roles = ['Administrator', 'Product Manager']
    queryset = Product.objects.prefetch_related("tags")

    lookup_field = "slug"


    def get_serializer_class(self):

        if self.request.method in ["PUT", "PATCH"]:
            return ProductCreateUpdateSerializer

        return ProductDetailSerializer



    def get_permissions(self):

        if self.request.method == "GET":
            return [permissions.AllowAny()]

        return [HasRavandRole()]



    def perform_update(self, serializer):

        product = serializer.save(
            updated_by=self.request.user
        )

        AuditLogService.log(
            user=self.request.user,
            action="UPDATE_PRODUCT",
            resource_type="product",
            resource_id=product.id,
            details={
                "title": product.title
            },
            request=self.request,
        )



    def perform_destroy(self, instance):

        AuditLogService.log(
            user=self.request.user,
            action="DELETE_PRODUCT",
            resource_type="product",
            resource_id=instance.id,
            details={
                "title": instance.title
            },
            request=self.request,
        )

        instance.soft_delete()