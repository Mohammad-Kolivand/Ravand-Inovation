from rest_framework import generics, permissions
from django_filters.rest_framework import DjangoFilterBackend

from .models import SEOSetting
from .serializers import SEOSettingSerializer
from apps.core.permissions import HasRavandRole
from apps.audit_logs.services import AuditLogService


class SEOSettingListCreateView(generics.ListCreateAPIView):
    required_roles = ['Administrator', 'SEO Manager']
    queryset = SEOSetting.objects.all()
    serializer_class = SEOSettingSerializer
    permission_classes = [HasRavandRole]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['content_type']


class SEOSettingDetailView(generics.RetrieveUpdateDestroyAPIView):
    required_roles = ['Administrator', 'SEO Manager']
    queryset = SEOSetting.objects.all()
    serializer_class = SEOSettingSerializer
    permission_classes = [HasRavandRole]

    def perform_update(self, serializer):
        instance = serializer.save()
        AuditLogService.log(
            user=self.request.user,
            action='UPDATE_SEO',
            resource_type='seo_setting',
            resource_id=instance.id,
            details={'content_type': instance.content_type, 'object_id': instance.object_id},
            request=self.request,
        )

    def perform_destroy(self, instance):
        AuditLogService.log(
            user=self.request.user,
            action='DELETE_SEO',
            resource_type='seo_setting',
            resource_id=instance.id,
            details={},
            request=self.request,
        )
        instance.delete()
