from rest_framework import serializers
from django.core.exceptions import ValidationError as DjangoValidationError

from apps.careers.services import scan_uploaded_file
from .models import MediaFile


class MediaFileSerializer(serializers.ModelSerializer):
    url = serializers.CharField(read_only=True)
    human_readable_size = serializers.CharField(read_only=True)

    class Meta:
        model = MediaFile
        fields = [
            'id', 'file', 'url', 'original_filename', 'file_type',
            'mime_type', 'file_size', 'human_readable_size', 'width',
            'height', 'alt_text', 'title', 'created_at',
        ]
        read_only_fields = ['id', 'file_size', 'mime_type', 'width', 'height', 'created_at']


class MediaFileUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = MediaFile
        fields = ['file', 'alt_text', 'title']

    def validate_file(self, file_obj):
        max_size = 20 * 1024 * 1024
        if file_obj.size > max_size:
            raise serializers.ValidationError('File size must not exceed 20 MB.')
        allowed_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.mp4', '.webm', '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.txt'}
        import os
        extension = os.path.splitext(file_obj.name)[1].lower()
        if extension not in allowed_extensions:
            raise serializers.ValidationError('This file extension is not allowed.')
        try:
            scan_uploaded_file(file_obj)
        except DjangoValidationError as exc:
            message = exc.messages[0] if getattr(exc, 'messages', None) else str(exc)
            raise serializers.ValidationError(message) from exc
        return file_obj

    def create(self, validated_data):
        request = self.context.get('request')
        file_obj = validated_data['file']

        import os
        from PIL import Image, UnidentifiedImageError

        media_file = MediaFile(
            original_filename=os.path.basename(file_obj.name),
            file_size=file_obj.size,
            uploaded_by=request.user if request else None,
        )

        # Browser-provided content_type is untrusted. Verify image contents before
        # accepting them as images; extension and MIME alone are not validation.
        mime_type = (getattr(file_obj, 'content_type', '') or '').lower()
        media_file.mime_type = mime_type[:100]
        extension = os.path.splitext(file_obj.name)[1].lower()

        if extension in {'.jpg', '.jpeg', '.png', '.webp', '.gif'}:
            try:
                file_obj.seek(0)
                with Image.open(file_obj) as img:
                    img.verify()
                file_obj.seek(0)
                with Image.open(file_obj) as img:
                    media_file.width = img.width
                    media_file.height = img.height
            except (UnidentifiedImageError, OSError, ValueError):
                raise serializers.ValidationError({'file': 'Uploaded image is not a valid image file.'})
            media_file.file_type = MediaFile.MediaType.IMAGE
        elif extension in {'.mp4', '.webm'}:
            media_file.file_type = MediaFile.MediaType.VIDEO
        else:
            media_file.file_type = MediaFile.MediaType.DOCUMENT

        media_file.file = file_obj
        media_file.save()

        return media_file
