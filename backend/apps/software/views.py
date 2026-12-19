from rest_framework import generics, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend

from .models import Software
from .serializers import (
    SoftwareListSerializer,
    SoftwareDetailSerializer,
    SoftwareCreateUpdateSerializer,
)
from apps.core.permissions import HasRavandRole
from apps.core.permissions.publication import PublishedPublicReadMixin
from apps.audit_logs.services import AuditLogService


class SoftwareListCreateView(PublishedPublicReadMixin, generics.ListCreateAPIView):
    required_roles = ['Administrator', 'Product Manager']
    queryset = Software.objects.all()

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return SoftwareCreateUpdateSerializer
        return SoftwareListSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [HasRavandRole()]

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'title']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        instance = serializer.save(created_by=self.request.user)
        AuditLogService.log(
            user=self.request.user,
            action='CREATE_SOFTWARE',
            resource_type='software',
            resource_id=instance.id,
            details={'title': instance.title},
            request=self.request,
        )


class SoftwareDetailView(PublishedPublicReadMixin, generics.RetrieveUpdateDestroyAPIView):
    required_roles = ['Administrator', 'Product Manager']
    queryset = Software.objects.all()
    lookup_field = 'slug'

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return SoftwareCreateUpdateSerializer
        return SoftwareDetailSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [HasRavandRole()]

    def perform_update(self, serializer):
        instance = serializer.save(updated_by=self.request.user)
        AuditLogService.log(
            user=self.request.user,
            action='UPDATE_SOFTWARE',
            resource_type='software',
            resource_id=instance.id,
            details={'title': instance.title},
            request=self.request,
        )

    def perform_destroy(self, instance):
        AuditLogService.log(
            user=self.request.user,
            action='DELETE_SOFTWARE',
            resource_type='software',
            resource_id=instance.id,
            details={'title': instance.title},
            request=self.request,
        )
        instance.delete()
