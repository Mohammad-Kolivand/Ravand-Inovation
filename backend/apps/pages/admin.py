from django.contrib import admin
from .models import Page, PageSection


class PageSectionInline(admin.TabularInline):
    model = PageSection
    extra = 0


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ['title', 'slug', 'template', 'status', 'created_at']
    list_filter = ['status', 'template']
    search_fields = ['title', 'slug']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [PageSectionInline]


@admin.register(PageSection)
class PageSectionAdmin(admin.ModelAdmin):
    list_display = ['title', 'page', 'order', 'is_active']
    list_filter = ['is_active', 'page']
    search_fields = ['title']
