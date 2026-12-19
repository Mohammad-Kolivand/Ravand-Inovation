import uuid
from django.db import models


class SEOSetting(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    content_type = models.CharField(max_length=100, db_index=True)
    object_id = models.CharField(max_length=100, db_index=True)
    meta_title = models.CharField(max_length=255, blank=True, default='')
    meta_description = models.TextField(blank=True, default='')
    meta_keywords = models.CharField(max_length=500, blank=True, default='')
    og_image = models.ImageField(upload_to='seo/og/', blank=True, null=True)
    canonical_url = models.URLField(max_length=500, blank=True, default='')
    robots = models.CharField(max_length=50, blank=True, default='index, follow')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'SEO Setting'
        verbose_name_plural = 'SEO Settings'
        unique_together = ['content_type', 'object_id']

    def __str__(self):
        return f"SEO for {self.content_type}:{self.object_id}"
