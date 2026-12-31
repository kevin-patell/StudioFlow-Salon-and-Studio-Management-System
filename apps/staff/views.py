from django.shortcuts import get_object_or_404, render

from .models import StaffMember


def staff_list(request):
    """Display active stylists, barbers, and salon specialists."""
    staff_members = (
        StaffMember.objects.filter(is_active=True)
        .prefetch_related("services")
        .order_by("display_order", "name")
    )
    return render(request, "staff/staff_list.html", {"staff_members": staff_members})


def staff_detail(request, slug):
    """Display full biography, specializations, and bookable services for a staff member."""
    member = get_object_or_404(
        StaffMember.objects.prefetch_related("services__category"),
        slug=slug,
        is_active=True,
    )
    offered_services = member.services.filter(is_active=True).select_related("category")
    return render(
        request,
        "staff/staff_detail.html",
        {"member": member, "offered_services": offered_services},
    )
