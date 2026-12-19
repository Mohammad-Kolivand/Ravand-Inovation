from django.contrib import admin
from .models import MediaFile


@admin.register(MediaFile)
class MediaFileAdmin(admin.ModelAdmin):
    list_display = ['original_filename', 'file_type', 'file_size', 'uploaded_by', 'created_at']
    list_filter = ['file_type']
    search_fields = ['original_filename', 'title']
    readonly_fields = ['file_size', 'mime_type', 'width', 'height', 'created_at']
