from django.contrib import admin

from .models import CustomerProfile


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "preferred_stylist", "created_at")
    search_fields = ("user__username", "user__first_name", "user__last_name", "user__email", "phone")
    list_select_related = ("user", "preferred_stylist")
