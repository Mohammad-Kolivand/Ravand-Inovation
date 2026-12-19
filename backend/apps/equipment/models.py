from django.db import models
from apps.core.models import TrackableModel, SluggedModel, StatusModel, SEOModel


class EquipmentCategory(TrackableModel, SluggedModel):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    image = models.ImageField(upload_to='equipment/categories/', blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta(TrackableModel.Meta):
        verbose_name = 'Equipment Category'
        verbose_name_plural = 'Equipment Categories'
        ordering = ['order', 'title']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self.generate_unique_slug()
        super().save(*args, **kwargs)


class Equipment(TrackableModel, SluggedModel, StatusModel, SEOModel):
    category = models.ForeignKey(
        EquipmentCategory,
        on_delete=models.CASCADE,
        related_name='equipment_items'
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    image = models.ImageField(upload_to='equipment/items/', blank=True, null=True)
    gallery = models.JSONField(default=list, blank=True)
    specifications = models.JSONField(default=dict, blank=True)
    documents = models.JSONField(default=list, blank=True)
    video = models.URLField(max_length=500, blank=True, default='')

    class Meta(TrackableModel.Meta):
        verbose_name = 'Equipment'
        verbose_name_plural = 'Equipment'
        ordering = ['category', 'title']

    def __str__(self):
        return f"{self.category.title} - {self.title}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self.generate_unique_slug()
        super().save(*args, **kwargs)
