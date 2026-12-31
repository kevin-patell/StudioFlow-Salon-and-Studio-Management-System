from django.contrib import admin

from .models import StaffMember


@admin.register(StaffMember)
class StaffMemberAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "experience_years", "is_featured", "is_active", "display_order")
    list_filter = ("is_featured", "is_active")
    list_editable = ("is_featured", "is_active", "display_order")
    search_fields = ("name", "role", "specializations", "bio")
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ("services",)
