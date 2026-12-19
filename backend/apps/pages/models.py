from django.db import models
from apps.core.models import TrackableModel, SluggedModel, StatusModel, SEOModel, OrderedModel


class Page(TrackableModel, SluggedModel, StatusModel, SEOModel):
    title = models.CharField(max_length=255)
    content = models.TextField(blank=True, default='')
    template = models.CharField(max_length=100, default='default')

    class Meta(TrackableModel.Meta):
        verbose_name = 'Page'
        verbose_name_plural = 'Pages'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self.generate_unique_slug()
        super().save(*args, **kwargs)


class PageSection(TrackableModel, OrderedModel):
    page = models.ForeignKey(Page, on_delete=models.CASCADE, related_name='sections')
    title = models.CharField(max_length=255, blank=True, default='')
    description = models.TextField(blank=True, default='')
    image = models.ImageField(upload_to='pages/sections/', blank=True, null=True)
    video = models.URLField(max_length=500, blank=True, default='')
    content = models.JSONField(default=dict, blank=True)

    class Meta(TrackableModel.Meta):
        verbose_name = 'Page Section'
        verbose_name_plural = 'Page Sections'
        ordering = ['order']

    def __str__(self):
        return f"{self.page.title} - {self.title}"
