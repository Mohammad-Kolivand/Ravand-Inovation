from rest_framework import serializers
from .models import Article


class ArticleSerializer(serializers.ModelSerializer):
    author_name = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = ["id", "title", "slug", "excerpt", "content", "cover_image", "status", "author_name", "published_at", "meta_title", "meta_description", "meta_keywords", "canonical_url", "robots", "created_at", "updated_at"]
        read_only_fields = ["id", "author_name", "published_at", "created_at", "updated_at"]

    def get_author_name(self, obj) -> str:
        return (obj.author.get_full_name() or obj.author.username) if obj.author else "Ravand Innovation"
