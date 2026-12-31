from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class StaffMember(models.Model):
    """Profile for a barber, stylist, colorist, or salon specialist."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="staff_profile",
    )
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    role = models.CharField(max_length=100)
    experience_years = models.PositiveIntegerField(default=1)
    experience_summary = models.CharField(
        max_length=220,
        blank=True,
        help_text="Short highlight, e.g. '8+ years in editorial cutting and balayage.'",
    )
    specializations = models.CharField(
        max_length=255,
        help_text="Comma-separated specializations (e.g. Balayage, Precision Cuts, Styling).",
    )
    bio = models.TextField()
    photo = models.ImageField(upload_to="staff/", blank=True, null=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    services = models.ManyToManyField(
        "services.Service",
        blank=True,
        related_name="staff_members",
    )
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name = "Staff member"
        verbose_name_plural = "Staff members"

    def __str__(self) -> str:
        return f"{self.name} — {self.role}"

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name) or "stylist"
            slug = base
            counter = 1
            while StaffMember.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                counter += 1
                slug = f"{base}-{counter}"
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def specialization_list(self) -> list[str]:
        return [item.strip() for item in self.specializations.split(",") if item.strip()]

    def get_absolute_url(self) -> str:
        return reverse("staff:detail", kwargs={"slug": self.slug})
