from django import forms
from django.contrib.auth import get_user_model

from apps.staff.models import StaffMember

from .models import CustomerProfile

User = get_user_model()


class CustomerProfileForm(forms.ModelForm):
    """Allows customers to update their contact info and styling preferences."""

    first_name = forms.CharField(
        max_length=80,
        required=True,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    last_name = forms.CharField(
        max_length=80,
        required=True,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={"class": "form-control"}),
    )

    class Meta:
        model = CustomerProfile
        fields = ("phone", "date_of_birth", "preferred_stylist", "notes")
        widgets = {
            "phone": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "+1 (555) 123-4567"}
            ),
            "date_of_birth": forms.DateInput(
                attrs={"class": "form-control", "type": "date"}
            ),
            "preferred_stylist": forms.Select(attrs={"class": "form-select"}),
            "notes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Any allergies, hair texture notes, or style preferences...",
                }
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        self.fields["preferred_stylist"].queryset = StaffMember.objects.filter(
            is_active=True
        ).order_by("display_order", "name")
        self.fields["preferred_stylist"].empty_label = "No preference"
        if user is not None:
            self.fields["first_name"].initial = user.first_name
            self.fields["last_name"].initial = user.last_name
            self.fields["email"].initial = user.email

    def clean_email(self) -> str:
        email = self.cleaned_data.get("email", "").strip().lower()
        qs = User.objects.filter(email__iexact=email)
        if self.user is not None:
            qs = qs.exclude(pk=self.user.pk)
        if qs.exists():
            raise forms.ValidationError("This email address is already used by another account.")
        return email

    def save(self, commit: bool = True):
        profile = super().save(commit=False)
        if self.user is not None:
            self.user.first_name = self.cleaned_data["first_name"].strip()
            self.user.last_name = self.cleaned_data["last_name"].strip()
            self.user.email = self.cleaned_data["email"].strip().lower()
            if commit:
                self.user.save(update_fields=["first_name", "last_name", "email"])
        if commit:
            profile.save()
        return profile
