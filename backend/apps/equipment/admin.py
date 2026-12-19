from django.contrib import admin
from .models import EquipmentCategory, Equipment


@admin.register(EquipmentCategory)
class EquipmentCategoryAdmin(admin.ModelAdmin):
    list_display = ['title', 'slug', 'order', 'is_active']
    list_filter = ['is_active']
    search_fields = ['title']
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ['title', 'slug', 'category', 'status', 'created_at']
    list_filter = ['status', 'category']
    search_fields = ['title', 'slug']
    prepopulated_fields = {'slug': ('title',)}
