import secrets
import string

from django.conf import settings
from django.db import models


def generate_reference_code() -> str:
    """Generate a short, readable appointment reference code such as SF-7K3M9Q."""
    alphabet = string.ascii_uppercase + string.digits
    token = "".join(secrets.choice(alphabet) for _ in range(6))
    return f"SF-{token}"


class Appointment(models.Model):
    """Represents a salon appointment request submitted by a guest or registered customer."""

    STATUS_PENDING = "pending"
    STATUS_CONFIRMED = "confirmed"
    STATUS_COMPLETED = "completed"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending Review"),
        (STATUS_CONFIRMED, "Confirmed"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    STATUS_BADGE_MAP = {
        STATUS_PENDING: "warning",
        STATUS_CONFIRMED: "success",
        STATUS_COMPLETED: "secondary",
        STATUS_CANCELLED: "danger",
    }

    reference_code = models.CharField(max_length=16, unique=True, editable=False)
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="appointments",
    )
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    service = models.ForeignKey(
        "services.Service",
        on_delete=models.PROTECT,
        related_name="appointments",
    )
    preferred_staff = models.ForeignKey(
        "staff.StaffMember",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="appointments",
    )
    preferred_date = models.DateField()
    preferred_time = models.TimeField()
    notes = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-preferred_date", "-preferred_time", "-created_at"]
        verbose_name = "Appointment"
        verbose_name_plural = "Appointments"

    def __str__(self) -> str:
        return f"{self.reference_code} — {self.full_name} ({self.service.name})"

    def save(self, *args, **kwargs):
        if not self.reference_code:
            code = generate_reference_code()
            while Appointment.objects.filter(reference_code=code).exists():
                code = generate_reference_code()
            self.reference_code = code
        super().save(*args, **kwargs)

    @property
    def status_badge_class(self) -> str:
        return self.STATUS_BADGE_MAP.get(self.status, "secondary")

    @property
    def can_cancel(self) -> bool:
        return self.status in {self.STATUS_PENDING, self.STATUS_CONFIRMED}
