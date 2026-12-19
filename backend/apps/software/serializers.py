from rest_framework import serializers
from .models import Software


class SoftwareListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Software
        fields = ['id', 'title', 'slug', 'description', 'technology_stack', 'status', 'created_at']


class SoftwareDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Software
        fields = [
            'id', 'title', 'slug', 'description', 'technology_stack',
            'features', 'images', 'video', 'documents', 'status',
            'meta_title', 'meta_description', 'meta_keywords', 'og_image',
            'canonical_url', 'robots',
            'created_at', 'updated_at',
        ]


class SoftwareCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Software
        fields = [
            'title', 'slug', 'description', 'technology_stack',
            'features', 'images', 'video', 'documents', 'status',
            'meta_title', 'meta_description', 'meta_keywords', 'og_image',
            'canonical_url', 'robots',
        ]
