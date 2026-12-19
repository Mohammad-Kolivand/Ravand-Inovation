from django.contrib import admin
from .models import SEOSetting


@admin.register(SEOSetting)
class SEOSettingAdmin(admin.ModelAdmin):
    list_display = ['content_type', 'object_id', 'meta_title', 'created_at']
    list_filter = ['content_type']
    search_fields = ['content_type', 'object_id', 'meta_title']
