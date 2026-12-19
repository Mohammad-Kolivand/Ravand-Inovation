from rest_framework import serializers
from .models import EquipmentCategory, Equipment


class EquipmentCategoryListSerializer(serializers.ModelSerializer):
    equipment_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = EquipmentCategory
        fields = ['id', 'title', 'slug', 'description', 'image', 'order', 'is_active', 'equipment_count']


class EquipmentCategoryDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = EquipmentCategory
        fields = ['id', 'title', 'slug', 'description', 'image', 'order', 'is_active']


class EquipmentListSerializer(serializers.ModelSerializer):
    category_title = serializers.CharField(source='category.title', read_only=True)

    class Meta:
        model = Equipment
        fields = [
            'id', 'title', 'slug', 'category', 'category_title',
            'description', 'image', 'status', 'created_at',
        ]


class EquipmentDetailSerializer(serializers.ModelSerializer):
    category_title = serializers.CharField(source='category.title', read_only=True)

    class Meta:
        model = Equipment
        fields = [
            'id', 'title', 'slug', 'category', 'category_title',
            'description', 'image', 'gallery', 'specifications',
            'documents', 'video', 'status',
            'meta_title', 'meta_description', 'meta_keywords', 'og_image',
            'canonical_url', 'robots',
            'created_at', 'updated_at',
        ]


class EquipmentCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Equipment
        fields = [
            'title', 'slug', 'category', 'description', 'image',
            'gallery', 'specifications', 'documents', 'video', 'status',
            'meta_title', 'meta_description', 'meta_keywords', 'og_image',
            'canonical_url', 'robots',
        ]
