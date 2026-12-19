from django.db import models
from apps.core.models import TrackableModel, SluggedModel, StatusModel, SEOModel


class Solution(TrackableModel, SluggedModel, StatusModel, SEOModel):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    image = models.ImageField(upload_to='solutions/', blank=True, null=True)
    sections = models.JSONField(default=list, blank=True)
    features = models.JSONField(default=list, blank=True)

    class Meta(TrackableModel.Meta):
        verbose_name = 'Solution'
        verbose_name_plural = 'Solutions'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self.generate_unique_slug()
        super().save(*args, **kwargs)
