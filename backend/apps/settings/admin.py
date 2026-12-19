from django.contrib import admin
from .models import SiteSetting


@admin.register(SiteSetting)
class SiteSettingAdmin(admin.ModelAdmin):
    list_display = ['company_name', 'contact_email', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['company_name']
