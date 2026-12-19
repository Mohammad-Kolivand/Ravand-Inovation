from django.db import models
from apps.core.models import TrackableModel, SluggedModel, StatusModel, SEOModel


class Software(TrackableModel, SluggedModel, StatusModel, SEOModel):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    technology_stack = models.JSONField(default=list, blank=True)
    features = models.JSONField(default=list, blank=True)
    images = models.JSONField(default=list, blank=True)
    video = models.URLField(max_length=500, blank=True, default='')
    documents = models.JSONField(default=list, blank=True)

    class Meta(TrackableModel.Meta):
        verbose_name = 'Software'
        verbose_name_plural = 'Software'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self.generate_unique_slug()
        super().save(*args, **kwargs)
