from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class ServiceCategory(models.Model):
    """Groups salon services into browsable sections (e.g., Hair, Color, Spa)."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name = "Service category"
        verbose_name_plural = "Service categories"

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name) or "category"
            slug = base
            counter = 1
            while ServiceCategory.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                counter += 1
                slug = f"{base}-{counter}"
            self.slug = slug
        super().save(*args, **kwargs)


class Service(models.Model):
    """Individual salon service offering with pricing, duration, and media."""

    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.CASCADE,
        related_name="services",
    )
    name = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    short_description = models.CharField(
        max_length=240,
        blank=True,
        help_text="Brief summary displayed on service cards.",
    )
    description = models.TextField()
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    duration_minutes = models.PositiveIntegerField(
        default=45,
        validators=[MinValueValidator(5)],
        help_text="Estimated duration in minutes.",
    )
    image = models.ImageField(upload_to="services/", blank=True, null=True)
    fallback_image = models.CharField(
        max_length=120,
        blank=True,
        help_text="Optional static asset path relative to static/, e.g. images/service-hair.svg.",
    )
    is_featured = models.BooleanField(default=False)
    is_popular = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["category__display_order", "category__name", "name"]
        verbose_name = "Service"
        verbose_name_plural = "Services"

    def __str__(self) -> str:
        return f"{self.name} ({self.category.name})"

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name) or "service"
            slug = base
            counter = 1
            while Service.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                counter += 1
                slug = f"{base}-{counter}"
            self.slug = slug
        if not self.short_description and self.description:
            text = self.description.strip()
            self.short_description = text[:237] + "..." if len(text) > 240 else text
        super().save(*args, **kwargs)

    @property
    def formatted_duration(self) -> str:
        hours, mins = divmod(self.duration_minutes, 60)
        if hours and mins:
            return f"{hours}h {mins}m"
        if hours:
            return f"{hours} hr" if hours == 1 else f"{hours} hrs"
        return f"{mins} min"

    def get_absolute_url(self) -> str:
        return reverse("services:detail", kwargs={"slug": self.slug})
