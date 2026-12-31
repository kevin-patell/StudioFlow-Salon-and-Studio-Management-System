from django.conf import settings
from django.db import models


class CustomerProfile(models.Model):
    """Extended profile details linked to a registered Django user."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="customer_profile",
    )
    phone = models.CharField(max_length=30, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    preferred_stylist = models.ForeignKey(
        "staff.StaffMember",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="preferred_by_customers",
    )
    notes = models.TextField(
        blank=True,
        help_text="Hair, skin, or styling preferences and any allergy notes.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Customer profile"
        verbose_name_plural = "Customer profiles"

    def __str__(self) -> str:
        full_name = self.user.get_full_name().strip()
        return full_name or self.user.username
