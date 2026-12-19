from django.db import models

from apps.core.models import (
    TrackableModel,
    SluggedModel,
    StatusModel,
    SEOModel,
    SoftDeleteModel,
)


class Product(TrackableModel, SluggedModel, StatusModel, SEOModel, SoftDeleteModel):
    """
    مدل اصلی محصولات سایت
    مدیریت محتوا، اطلاعات فنی، رسانه و برچسب‌ها
    """

    title = models.CharField(max_length=255, verbose_name="عنوان محصول")

    short_description = models.CharField(
        max_length=500, blank=True, default="", verbose_name="توضیح کوتاه"
    )

    full_description = models.TextField(
        blank=True, default="", verbose_name="توضیحات کامل"
    )

    cover_image = models.ImageField(
        upload_to="products/covers/", blank=True, null=True, verbose_name="تصویر کاور"
    )

    gallery_images = models.JSONField(
        default=list, blank=True, null=True, verbose_name="گالری تصاویر"
    )

    video = models.URLField(
        max_length=500, blank=True, default="", verbose_name="ویدیو معرفی"
    )

    technical_features = models.JSONField(
        default=list, blank=True, verbose_name="ویژگی‌های فنی"
    )

    specifications = models.JSONField(
        default=dict, blank=True, verbose_name="مشخصات محصول"
    )

    downloadable_files = models.JSONField(
        default=list, blank=True, verbose_name="فایل‌های قابل دانلود"
    )

    # ==========================
    # Tags
    # ==========================

    tags = models.ManyToManyField(
        "tags.Tag", blank=True, related_name="products", verbose_name="برچسب‌ها"
    )

    class Meta(TrackableModel.Meta):
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        """
        Generate slug automatically
        """

        if not self.slug:
            self.slug = self.generate_unique_slug()

        super().save(*args, **kwargs)
