from django import forms

from apps.services.models import Service, ServiceCategory
from apps.staff.models import StaffMember


class ServiceManageForm(forms.ModelForm):
    """Dashboard form for creating and editing salon services."""

    class Meta:
        model = Service
        fields = (
            "category",
            "name",
            "short_description",
            "description",
            "price",
            "duration_minutes",
            "image",
            "fallback_image",
            "is_featured",
            "is_popular",
            "is_active",
        )
        widgets = {
            "category": forms.Select(attrs={"class": "form-select"}),
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "short_description": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "price": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0"}),
            "duration_minutes": forms.NumberInput(attrs={"class": "form-control", "min": "5"}),
            "image": forms.ClearableFileInput(attrs={"class": "form-control", "accept": "image/*"}),
            "fallback_image": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "images/service-hair.svg"}
            ),
            "is_featured": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "is_popular": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].queryset = ServiceCategory.objects.order_by(
            "display_order", "name"
        )


class StaffManageForm(forms.ModelForm):
    """Dashboard form for creating and editing staff member profiles."""

    class Meta:
        model = StaffMember
        fields = (
            "name",
            "role",
            "experience_years",
            "experience_summary",
            "specializations",
            "bio",
            "photo",
            "email",
            "phone",
            "services",
            "display_order",
            "is_featured",
            "is_active",
        )
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "role": forms.TextInput(attrs={"class": "form-control"}),
            "experience_years": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "experience_summary": forms.TextInput(attrs={"class": "form-control"}),
            "specializations": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Balayage, Precision Cuts, Styling",
                }
            ),
            "bio": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "photo": forms.ClearableFileInput(attrs={"class": "form-control", "accept": "image/*"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "services": forms.CheckboxSelectMultiple(),
            "display_order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "is_featured": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["services"].queryset = Service.objects.select_related("category").order_by(
            "category__display_order", "name"
        )
