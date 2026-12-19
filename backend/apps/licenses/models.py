from django.db import models
from apps.core.models import TrackableModel, SluggedModel, StatusModel, SEOModel


class License(TrackableModel, SluggedModel, StatusModel, SEOModel):
    title = models.CharField(max_length=255)
    vendor = models.CharField(max_length=255, blank=True, default='')
    description = models.TextField(blank=True, default='')
    image = models.ImageField(upload_to='licenses/', blank=True, null=True)
    documents = models.JSONField(default=list, blank=True)
    features = models.JSONField(default=list, blank=True)

    class Meta(TrackableModel.Meta):
        verbose_name = 'License'
        verbose_name_plural = 'Licenses'

    def __str__(self):
        return f"{self.title} - {self.vendor}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self.generate_unique_slug()
        super().save(*args, **kwargs)
