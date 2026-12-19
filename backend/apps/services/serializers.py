from rest_framework import serializers
from .models import Service


class ServiceListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ['id', 'title', 'slug', 'description', 'image', 'icon', 'order', 'is_active', 'created_at']


class ServiceDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = [
            'id', 'title', 'slug', 'description', 'image', 'icon',
            'features', 'order', 'is_active', 'meta_title', 'meta_description',
            'meta_keywords', 'og_image', 'canonical_url', 'robots',
            'created_at', 'updated_at',
        ]


class ServiceCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = [
            'title', 'slug', 'description', 'image', 'icon',
            'features', 'order', 'is_active', 'meta_title', 'meta_description',
            'meta_keywords', 'og_image', 'canonical_url', 'robots',
        ]
