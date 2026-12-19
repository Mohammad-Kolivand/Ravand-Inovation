import uuid
from django.db import models
from django.utils.text import slugify


class TimeStampedModel(models.Model):
    """Abstract base model with created/updated timestamps."""

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]


class UUIDModel(models.Model):
    """Abstract base model with UUID primary key."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class SluggedModel(models.Model):
    """Abstract model that auto-generates slug from title."""

    slug = models.SlugField(max_length=255, unique=True, db_index=True)

    class Meta:
        abstract = True

    def generate_unique_slug(self, queryset=None):
        base_slug = slugify(self.title)
        slug = base_slug
        counter = 1

        qs = queryset or self.__class__.objects.all()

        if self.pk:
            qs = qs.exclude(pk=self.pk)

        while qs.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1

        return slug

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self.generate_unique_slug()

        super().save(*args, **kwargs)


class StatusModel(models.Model):
    """Abstract model with publish/draft/archive status."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"

    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.DRAFT, db_index=True
    )

    class Meta:
        abstract = True

    def publish(self):
        self.status = self.Status.PUBLISHED
        self.save(update_fields=["status", "updated_at"])

    def archive(self):
        self.status = self.Status.ARCHIVED
        self.save(update_fields=["status", "updated_at"])

    def revert_to_draft(self):
        self.status = self.Status.DRAFT
        self.save(update_fields=["status", "updated_at"])


class SEOModel(models.Model):
    """Abstract model for SEO fields."""

    meta_title = models.CharField(max_length=255, blank=True, default="")
    meta_description = models.TextField(blank=True, default="")
    meta_keywords = models.CharField(max_length=500, blank=True, default="")
    og_image = models.ImageField(upload_to="seo/og/", blank=True, null=True)
    canonical_url = models.URLField(max_length=500, blank=True, default="")
    robots = models.CharField(max_length=50, blank=True, default="index, follow")

    class Meta:
        abstract = True


class OrderedModel(models.Model):
    """Abstract model for ordering."""

    order = models.PositiveIntegerField(default=0, db_index=True)

    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        abstract = True
        ordering = ["order"]


class SoftDeleteModel(models.Model):
    """Abstract model for soft delete."""

    is_deleted = models.BooleanField(default=False, db_index=True)

    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True

    def soft_delete(self):
        from django.utils import timezone

        self.is_deleted = True
        self.deleted_at = timezone.now()

        self.save(update_fields=["is_deleted", "deleted_at"])

    def restore(self):
        self.is_deleted = False
        self.deleted_at = None

        self.save(update_fields=["is_deleted", "deleted_at"])


class TrackableModel(TimeStampedModel, UUIDModel):
    """Base model with UUID, timestamps, and tracking."""

    created_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_created",
    )

    updated_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_updated",
    )

    class Meta(TimeStampedModel.Meta):
        abstract = True
