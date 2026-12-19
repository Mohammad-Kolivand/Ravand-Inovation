from rest_framework import generics, permissions, filters, status
from rest_framework.response import Response
from django.conf import settings
from django_filters.rest_framework import DjangoFilterBackend

from .models import MediaFile
from .serializers import MediaFileSerializer, MediaFileUploadSerializer
from apps.core.permissions import HasRavandRole
from apps.audit_logs.services import AuditLogService


class MediaFileListCreateView(generics.ListCreateAPIView):
    required_roles = ['Administrator', 'Content Manager', 'Product Manager']
    queryset = MediaFile.objects.all()

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return MediaFileUploadSerializer
        return MediaFileSerializer

    def get_permissions(self):
        # The media library contains filenames and document URLs; keep the library
        # private to administrators rather than exposing every uploaded file.
        return [HasRavandRole()]

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['file_type']
    search_fields = ['original_filename', 'title', 'alt_text']
    ordering_fields = ['created_at', 'file_size']
    ordering = ['-created_at']

    def create(self, request, *args, **kwargs):
        if not settings.MEDIA_UPLOADS_ENABLED:
            return Response(
                {"detail": "Media uploads are disabled until persistent storage is configured."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        media_file = serializer.save(uploaded_by=self.request.user)
        AuditLogService.log(
            user=self.request.user,
            action='UPLOAD_MEDIA',
            resource_type='media_file',
            resource_id=str(media_file.id),
            details={'filename': media_file.original_filename},
            request=self.request,
        )


class MediaFileDetailView(generics.RetrieveUpdateDestroyAPIView):
    required_roles = ['Administrator', 'Content Manager', 'Product Manager']
    queryset = MediaFile.objects.all()
    serializer_class = MediaFileSerializer
    permission_classes = [HasRavandRole]

    def perform_update(self, serializer):
        media_file = serializer.save()
        AuditLogService.log(
            user=self.request.user,
            action='UPDATE_MEDIA',
            resource_type='media_file',
            resource_id=media_file.id,
            details={'filename': media_file.original_filename},
            request=self.request,
        )

    def perform_destroy(self, instance):
        AuditLogService.log(
            user=self.request.user,
            action='DELETE_MEDIA',
            resource_type='media_file',
            resource_id=instance.id,
            details={'filename': instance.original_filename},
            request=self.request,
        )
        instance.file.delete(save=False)
        instance.delete()
