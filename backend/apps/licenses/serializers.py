from rest_framework import serializers
from .models import License


class LicenseListSerializer(serializers.ModelSerializer):
    class Meta:
        model = License
        fields = ['id', 'title', 'slug', 'vendor', 'description', 'image', 'status', 'created_at']


class LicenseDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = License
        fields = [
            'id', 'title', 'slug', 'vendor', 'description', 'image',
            'documents', 'features', 'status', 'meta_title', 'meta_description',
            'meta_keywords', 'og_image', 'canonical_url', 'robots',
            'created_at', 'updated_at',
        ]


class LicenseCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = License
        fields = [
            'title', 'slug', 'vendor', 'description', 'image',
            'documents', 'features', 'status', 'meta_title', 'meta_description',
            'meta_keywords', 'og_image', 'canonical_url', 'robots',
        ]
