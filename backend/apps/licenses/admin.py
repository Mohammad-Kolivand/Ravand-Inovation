from django.contrib import admin
from .models import License


@admin.register(License)
class LicenseAdmin(admin.ModelAdmin):
    list_display = ['title', 'slug', 'vendor', 'status', 'created_at']
    list_filter = ['status', 'vendor']
    search_fields = ['title', 'slug', 'vendor']
    prepopulated_fields = {'slug': ('title',)}
