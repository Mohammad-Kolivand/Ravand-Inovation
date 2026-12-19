from rest_framework import serializers
from .models import Page, PageSection


class PageSectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PageSection
        fields = [
            'id', 'title', 'description', 'image', 'video',
            'content', 'order', 'is_active', 'created_at',
        ]


class PageListSerializer(serializers.ModelSerializer):
    sections_count = serializers.SerializerMethodField()

    class Meta:
        model = Page
        fields = ['id', 'title', 'slug', 'template', 'status', 'sections_count', 'created_at']

    def get_sections_count(self, obj) -> int:
        return obj.sections.count()


class PageDetailSerializer(serializers.ModelSerializer):
    sections = PageSectionSerializer(many=True, read_only=True)

    class Meta:
        model = Page
        fields = [
            'id', 'title', 'slug', 'content', 'template', 'sections', 'status',
            'meta_title', 'meta_description', 'meta_keywords', 'og_image',
            'canonical_url', 'robots',
            'created_at', 'updated_at',
        ]


class PageCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Page
        fields = [
            'title', 'slug', 'content', 'template', 'status',
            'meta_title', 'meta_description', 'meta_keywords', 'og_image',
            'canonical_url', 'robots',
        ]


class PageSectionCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PageSection
        fields = [
            'page', 'title', 'description', 'image', 'video',
            'content', 'order', 'is_active',
        ]
