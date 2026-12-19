from django.contrib import admin
from .models import Software


@admin.register(Software)
class SoftwareAdmin(admin.ModelAdmin):
    list_display = ['title', 'slug', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['title', 'slug']
    prepopulated_fields = {'slug': ('title',)}
