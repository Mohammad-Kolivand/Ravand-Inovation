from django.db import models
from django.utils.text import slugify


class Tag(models.Model):
    """
    مدل تگ برای دسته‌بندی و برچسب‌گذاری محصولات و محتوا
    """

    name = models.CharField(max_length=100, unique=True, verbose_name="نام تگ")

    slug = models.SlugField(
        max_length=120,
        unique=True,
        blank=True,
        allow_unicode=True,
        verbose_name="اسلاگ",
    )

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "تگ"
        verbose_name_plural = "تگ‌ها"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        """
        ساخت خودکار slug از نام تگ
        """

        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
