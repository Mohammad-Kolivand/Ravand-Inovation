from rest_framework import generics, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend

from .models import Page, PageSection
from .serializers import (
    PageListSerializer,
    PageDetailSerializer,
    PageCreateUpdateSerializer,
    PageSectionSerializer,
    PageSectionCreateUpdateSerializer,
)
from apps.core.permissions import (HasRavandRole, user_has_ravand_role)
from apps.core.permissions.publication import PublishedPublicReadMixin
from apps.audit_logs.services import AuditLogService


class PageListCreateView(PublishedPublicReadMixin, generics.ListCreateAPIView):
    required_roles = ['Administrator', 'Content Manager']
    queryset = Page.objects.all()

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PageCreateUpdateSerializer
        return PageListSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [HasRavandRole()]

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'template']
    search_fields = ['title']
    ordering_fields = ['created_at', 'title']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        instance = serializer.save(created_by=self.request.user)
        AuditLogService.log(
            user=self.request.user,
            action='CREATE_PAGE',
            resource_type='page',
            resource_id=instance.id,
            details={'title': instance.title},
            request=self.request,
        )


class PageDetailView(PublishedPublicReadMixin, generics.RetrieveUpdateDestroyAPIView):
    required_roles = ['Administrator', 'Content Manager']
    queryset = Page.objects.prefetch_related('sections').all()
    lookup_field = 'slug'

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return PageCreateUpdateSerializer
        return PageDetailSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [HasRavandRole()]

    def perform_update(self, serializer):
        instance = serializer.save(updated_by=self.request.user)
        AuditLogService.log(
            user=self.request.user,
            action='UPDATE_PAGE',
            resource_type='page',
            resource_id=instance.id,
            details={'title': instance.title},
            request=self.request,
        )

    def perform_destroy(self, instance):
        AuditLogService.log(
            user=self.request.user,
            action='DELETE_PAGE',
            resource_type='page',
            resource_id=instance.id,
            details={'title': instance.title},
            request=self.request,
        )
        instance.delete()


class PageSectionListCreateView(generics.ListCreateAPIView):
    required_roles = ['Administrator', 'Content Manager']
    queryset = PageSection.objects.select_related('page').all()

    def get_queryset(self):
        queryset = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if self.request.method == 'GET' and not user_has_ravand_role(user, ['Administrator', 'Content Manager']):
            queryset = queryset.filter(is_active=True, page__status='published')
        return queryset
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PageSectionCreateUpdateSerializer
        return PageSectionSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [HasRavandRole()]

    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['page', 'is_active']

    def perform_create(self, serializer):
        instance = serializer.save(created_by=self.request.user)
        AuditLogService.log(
            user=self.request.user,
            action='CREATE_PAGE_SECTION',
            resource_type='page_section',
            resource_id=instance.id,
            details={'title': instance.title, 'page_id': str(instance.page_id)},
            request=self.request,
        )


class PageSectionDetailView(generics.RetrieveUpdateDestroyAPIView):
    required_roles = ['Administrator', 'Content Manager']
    queryset = PageSection.objects.select_related('page').all()

    def get_queryset(self):
        queryset = super().get_queryset()
        user = getattr(self.request, 'user', None)
        if self.request.method == 'GET' and not user_has_ravand_role(user, ['Administrator', 'Content Manager']):
            queryset = queryset.filter(is_active=True, page__status='published')
        return queryset
    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return PageSectionCreateUpdateSerializer
        return PageSectionSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [HasRavandRole()]

    def perform_update(self, serializer):
        instance = serializer.save(updated_by=self.request.user)
        AuditLogService.log(
            user=self.request.user,
            action='UPDATE_PAGE_SECTION',
            resource_type='page_section',
            resource_id=instance.id,
            details={'title': instance.title},
            request=self.request,
        )

    def perform_destroy(self, instance):
        AuditLogService.log(
            user=self.request.user,
            action='DELETE_PAGE_SECTION',
            resource_type='page_section',
            resource_id=instance.id,
            details={'title': instance.title},
            request=self.request,
        )
        instance.delete()
