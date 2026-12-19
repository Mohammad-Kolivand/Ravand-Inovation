from rest_framework import serializers

from .models import Product

from apps.tags.models import Tag
from apps.tags.serializers import TagSerializer


class ProductListSerializer(serializers.ModelSerializer):
    """
    Product list response
    """

    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = Product

        fields = [
            "id",
            "title",
            "slug",
            "short_description",
            "cover_image",
            "status",
            "tags",
            "created_at",
            "updated_at",
        ]


class ProductDetailSerializer(serializers.ModelSerializer):
    """
    Product detail response
    """

    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = Product

        fields = [
            "id",
            "title",
            "slug",
            "short_description",
            "full_description",
            "cover_image",
            "gallery_images",
            "video",
            "technical_features",
            "specifications",
            "downloadable_files",
            "status",
            "tags",
            # SEO
            "meta_title",
            "meta_description",
            "meta_keywords",
            "og_image",
            "canonical_url",
            "robots",
            "created_at",
            "updated_at",
        ]


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Create / Update product
    """

    tags = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(), many=True, required=False
    )

    class Meta:
        model = Product

        fields = [
            "title",
            "slug",
            "short_description",
            "full_description",
            "cover_image",
            "gallery_images",
            "video",
            "technical_features",
            "specifications",
            "downloadable_files",
            "status",
            "tags",
            # SEO
            "meta_title",
            "meta_description",
            "meta_keywords",
            "og_image",
            "canonical_url",
            "robots",
        ]

    def validate_title(self, value):

        if not value.strip():
            raise serializers.ValidationError("عنوان محصول نمی‌تواند خالی باشد.")

        return value.strip()

    def create(self, validated_data):

        tags = validated_data.pop("tags", [])

        product = Product.objects.create(**validated_data)

        product.tags.set(tags)

        return product

    def update(self, instance, validated_data):

        tags = validated_data.pop("tags", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        if tags is not None:
            instance.tags.set(tags)

        return instance
