from rest_framework import serializers
from .models import Solution


class SolutionListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Solution
        fields = ['id', 'title', 'slug', 'description', 'image', 'status', 'created_at']


class SolutionDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Solution
        fields = [
            'id', 'title', 'slug', 'description', 'image', 'sections',
            'features', 'status', 'meta_title', 'meta_description',
            'meta_keywords', 'og_image', 'canonical_url', 'robots',
            'created_at', 'updated_at',
        ]


class SolutionCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Solution
        fields = [
            'title', 'slug', 'description', 'image', 'sections',
            'features', 'status', 'meta_title', 'meta_description',
            'meta_keywords', 'og_image', 'canonical_url', 'robots',
        ]
