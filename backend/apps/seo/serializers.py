from rest_framework import serializers
from .models import SEOSetting


class SEOSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SEOSetting
        fields = [
            'id', 'content_type', 'object_id', 'meta_title', 'meta_description',
            'meta_keywords', 'og_image', 'canonical_url', 'robots',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
