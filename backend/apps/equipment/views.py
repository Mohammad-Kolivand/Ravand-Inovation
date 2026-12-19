from rest_framework import generics, permissions, filters
from django.db.models import Count
from django_filters.rest_framework import DjangoFilterBackend

from .models import EquipmentCategory, Equipment
from .serializers import (
    EquipmentCategoryListSerializer,
    EquipmentCategoryDetailSerializer,
    EquipmentListSerializer,
    EquipmentDetailSerializer,
    EquipmentCreateUpdateSerializer,
)
from apps.core.permissions import HasRavandRole, user_has_ravand_role
from apps.core.permissions.publication import PublishedPublicReadMixin
from apps.audit_logs.services import AuditLogService




class ActiveEquipmentCategoryPublicReadMixin:
    def get_queryset(self):
        queryset = super().get_queryset()

        if self.request.method != 'GET':
            return queryset

        user = self.request.user

        can_view_inactive = (
            user.is_authenticated
            and (
                user.is_staff
                or user_has_ravand_role(user, self.required_roles)
            )
        )

        if not can_view_inactive:
            queryset = queryset.filter(is_active=True)

        return queryset

class EquipmentCategoryListCreateView(ActiveEquipmentCategoryPublicReadMixin, generics.ListCreateAPIView):
    required_roles = ['Administrator', 'Product Manager']
    queryset = EquipmentCategory.objects.annotate(
        equipment_count=Count('equipment_items')
    )

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return EquipmentCategoryDetailSerializer
        return EquipmentCategoryListSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [HasRavandRole()]

    ordering_fields = ['order', 'title']
    ordering = ['order']

    def perform_create(self, serializer):
        instance = serializer.save(created_by=self.request.user)
        AuditLogService.log(
            user=self.request.user,
            action='CREATE_EQUIPMENT_CATEGORY',
            resource_type='equipment_category',
            resource_id=instance.id,
            details={'title': instance.title},
            request=self.request,
        )


class EquipmentCategoryDetailView(ActiveEquipmentCategoryPublicReadMixin, generics.RetrieveUpdateDestroyAPIView):
    required_roles = ['Administrator', 'Product Manager']
    queryset = EquipmentCategory.objects.all()
    lookup_field = 'slug'

    def get_serializer_class(self):
        return EquipmentCategoryDetailSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [HasRavandRole()]

    def perform_update(self, serializer):
        instance = serializer.save(updated_by=self.request.user)
        AuditLogService.log(
            user=self.request.user,
            action='UPDATE_EQUIPMENT_CATEGORY',
            resource_type='equipment_category',
            resource_id=instance.id,
            details={'title': instance.title},
            request=self.request,
        )

    def perform_destroy(self, instance):
        AuditLogService.log(
            user=self.request.user,
            action='DELETE_EQUIPMENT_CATEGORY',
            resource_type='equipment_category',
            resource_id=instance.id,
            details={'title': instance.title},
            request=self.request,
        )
        instance.delete()


class EquipmentListCreateView(PublishedPublicReadMixin, generics.ListCreateAPIView):
    required_roles = ['Administrator', 'Product Manager']
    queryset = Equipment.objects.select_related('category').all()

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return EquipmentCreateUpdateSerializer
        return EquipmentListSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [HasRavandRole()]

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'status']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'title']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        instance = serializer.save(created_by=self.request.user)
        AuditLogService.log(
            user=self.request.user,
            action='CREATE_EQUIPMENT',
            resource_type='equipment',
            resource_id=instance.id,
            details={'title': instance.title},
            request=self.request,
        )


class EquipmentDetailView(PublishedPublicReadMixin, generics.RetrieveUpdateDestroyAPIView):
    required_roles = ['Administrator', 'Product Manager']
    queryset = Equipment.objects.select_related('category').all()
    lookup_field = 'slug'

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return EquipmentCreateUpdateSerializer
        return EquipmentDetailSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [HasRavandRole()]

    def perform_update(self, serializer):
        instance = serializer.save(updated_by=self.request.user)
        AuditLogService.log(
            user=self.request.user,
            action='UPDATE_EQUIPMENT',
            resource_type='equipment',
            resource_id=instance.id,
            details={'title': instance.title},
            request=self.request,
        )

    def perform_destroy(self, instance):
        AuditLogService.log(
            user=self.request.user,
            action='DELETE_EQUIPMENT',
            resource_type='equipment',
            resource_id=instance.id,
            details={'title': instance.title},
            request=self.request,
        )
        instance.delete()
