from django.db import models
from apps.core.models import TrackableModel, OrderedModel, SEOModel


class Service(TrackableModel, OrderedModel, SEOModel):
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, db_index=True)
    description = models.TextField(blank=True, default='')
    image = models.ImageField(upload_to='services/', blank=True, null=True)
    icon = models.CharField(max_length=100, blank=True, default='')
    features = models.JSONField(default=list, blank=True)

    class Meta(TrackableModel.Meta):
        verbose_name = 'Service'
        verbose_name_plural = 'Services'
        ordering = ['order', 'title']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        from django.utils.text import slugify
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            qs = Service.objects.all()
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            while qs.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)
