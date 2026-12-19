from rest_framework import generics, permissions
from rest_framework.response import Response

from .models import SiteSetting
from .serializers import SiteSettingSerializer, SiteSettingPublicSerializer
from apps.core.permissions import HasRavandRole
from apps.audit_logs.services import AuditLogService


class SiteSettingPublicView(generics.RetrieveAPIView):
    serializer_class = SiteSettingPublicSerializer
    permission_classes = [permissions.AllowAny]

    def get_object(self):
        return SiteSetting.get_active()

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        if not instance:
            return Response({
                'success': True,
                'data': {},
                'message': 'No site settings configured.',
            })
        serializer = self.get_serializer(instance)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': '',
        })


class SiteSettingListCreateView(generics.ListCreateAPIView):
    required_roles = ['Administrator']
    queryset = SiteSetting.objects.all()
    serializer_class = SiteSettingSerializer
    permission_classes = [HasRavandRole]

    def perform_create(self, serializer):
        instance = serializer.save()
        AuditLogService.log(
            user=self.request.user,
            action='CREATE_SITE_SETTING',
            resource_type='site_setting',
            resource_id=instance.id,
            details={'company_name': instance.company_name},
            request=self.request,
        )


class SiteSettingDetailView(generics.RetrieveUpdateDestroyAPIView):
    required_roles = ['Administrator']
    queryset = SiteSetting.objects.all()
    serializer_class = SiteSettingSerializer
    permission_classes = [HasRavandRole]

    def perform_update(self, serializer):
        instance = serializer.save()
        AuditLogService.log(
            user=self.request.user,
            action='UPDATE_SITE_SETTING',
            resource_type='site_setting',
            resource_id=instance.id,
            details={'company_name': instance.company_name},
            request=self.request,
        )

    def perform_destroy(self, instance):
        AuditLogService.log(
            user=self.request.user,
            action='DELETE_SITE_SETTING',
            resource_type='site_setting',
            resource_id=instance.id,
            details={},
            request=self.request,
        )
        instance.delete()
