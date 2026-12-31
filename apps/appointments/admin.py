from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "reference_code",
        "full_name",
        "service",
        "preferred_staff",
        "preferred_date",
        "preferred_time",
        "status",
    )
    list_filter = ("status", "preferred_date", "service__category")
    list_editable = ("status",)
    search_fields = ("reference_code", "full_name", "email", "phone", "service__name")
    readonly_fields = ("reference_code", "created_at", "updated_at")
    list_select_related = ("service", "preferred_staff", "customer")
