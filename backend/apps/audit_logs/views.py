from rest_framework import generics, permissions
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import AuditLog
from .serializers import AuditLogSerializer
from apps.core.pagination import StandardResultsPagination
from apps.core.permissions import HasRavandRole


class AuditLogListView(generics.ListAPIView):
    serializer_class = AuditLogSerializer
    permission_classes = [HasRavandRole]
    required_roles = ["Administrator"]
    queryset = AuditLog.objects.select_related('user').all()
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['action', 'user', 'resource_type']
    search_fields = ['action', 'resource_type', 'resource_id', 'ip_address']
    ordering_fields = ['created_at', 'action']
    ordering = ['-created_at']
    pagination_class = StandardResultsPagination


class AuditLogDetailView(generics.RetrieveAPIView):
    serializer_class = AuditLogSerializer
    permission_classes = [HasRavandRole]
    required_roles = ["Administrator"]
    queryset = AuditLog.objects.select_related('user').all()
