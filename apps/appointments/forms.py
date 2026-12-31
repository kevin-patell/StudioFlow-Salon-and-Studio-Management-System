from datetime import time

from django import forms
from django.utils import timezone

from apps.services.models import Service
from apps.staff.models import StaffMember

from .models import Appointment


class AppointmentRequestForm(forms.ModelForm):
    """Public and authenticated appointment booking request form."""

    class Meta:
        model = Appointment
        fields = (
            "service",
            "preferred_staff",
            "preferred_date",
            "preferred_time",
            "full_name",
            "email",
            "phone",
            "notes",
        )
        widgets = {
            "service": forms.Select(attrs={"class": "form-select form-select-lg"}),
            "preferred_staff": forms.Select(attrs={"class": "form-select form-select-lg"}),
            "preferred_date": forms.DateInput(
                attrs={"class": "form-control form-control-lg", "type": "date"}
            ),
            "preferred_time": forms.TimeInput(
                attrs={
                    "class": "form-control form-control-lg",
                    "type": "time",
                    "min": "09:00",
                    "max": "19:00",
                    "step": "900",
                }
            ),
            "full_name": forms.TextInput(
                attrs={
                    "class": "form-control form-control-lg",
                    "placeholder": "Your full name",
                    "autocomplete": "name",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": "form-control form-control-lg",
                    "placeholder": "you@example.com",
                    "autocomplete": "email",
                }
            ),
            "phone": forms.TextInput(
                attrs={
                    "class": "form-control form-control-lg",
                    "placeholder": "+1 (555) 123-4567",
                    "autocomplete": "tel",
                }
            ),
            "notes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Optional notes (hair length, inspiration, sensitivities, etc.)",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["service"].queryset = Service.objects.filter(
            is_active=True, category__is_active=True
        ).select_related("category")
        self.fields["service"].empty_label = "Select a salon service..."
        self.fields["preferred_staff"].queryset = StaffMember.objects.filter(
            is_active=True
        ).order_by("display_order", "name")
        self.fields["preferred_staff"].empty_label = "No preference (first available)"
        self.fields["preferred_date"].widget.attrs["min"] = timezone.localdate().isoformat()

    def clean_full_name(self) -> str:
        name = self.cleaned_data.get("full_name", "").strip()
        if len(name) < 2:
            raise forms.ValidationError("Please enter your full name.")
        return name

    def clean_phone(self) -> str:
        phone = self.cleaned_data.get("phone", "").strip()
        digits = [ch for ch in phone if ch.isdigit()]
        if len(digits) < 7:
            raise forms.ValidationError("Please enter a valid contact phone number.")
        return phone

    def clean_preferred_date(self):
        preferred_date = self.cleaned_data.get("preferred_date")
        if preferred_date and preferred_date < timezone.localdate():
            raise forms.ValidationError("Please choose today or a future date.")
        return preferred_date

    def clean_preferred_time(self):
        preferred_time = self.cleaned_data.get("preferred_time")
        if preferred_time and not (time(8, 0) <= preferred_time <= time(20, 0)):
            raise forms.ValidationError(
                "Please choose a time between 8:00 AM and 8:00 PM."
            )
        return preferred_time
