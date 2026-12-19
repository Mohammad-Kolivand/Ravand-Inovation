from rest_framework import serializers
from .models import SiteSetting


class SiteSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSetting
        fields = [
            'id', 'company_name', 'logo', 'favicon', 'contact_email',
            'contact_phone', 'address', 'social_links', 'footer_text',
            'copyright_text', 'meta_title', 'meta_description',
            'google_analytics_id', 'is_active', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class SiteSettingPublicSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSetting
        fields = [
            'company_name', 'logo', 'favicon', 'contact_email',
            'contact_phone', 'address', 'social_links', 'footer_text',
            'copyright_text', 'meta_title', 'meta_description',
        ]
