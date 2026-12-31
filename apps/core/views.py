from django.contrib import messages
from django.shortcuts import redirect, render

from apps.services.models import Service, ServiceCategory
from apps.staff.models import StaffMember

from .forms import ContactForm


def home(request):
    """Public landing page featuring highlights, services, pricing preview, and team."""
    featured_services = (
        Service.objects.filter(is_active=True, is_featured=True)
        .select_related("category")
        .order_by("category__display_order", "name")[:6]
    )
    if not featured_services.exists():
        featured_services = (
            Service.objects.filter(is_active=True)
            .select_related("category")
            .order_by("category__display_order", "name")[:6]
        )

    popular_services = (
        Service.objects.filter(is_active=True, is_popular=True)
        .select_related("category")
        .order_by("price")[:6]
    )
    if not popular_services.exists():
        popular_services = (
            Service.objects.filter(is_active=True)
            .select_related("category")
            .order_by("price")[:6]
        )

    categories = ServiceCategory.objects.filter(is_active=True).order_by(
        "display_order", "name"
    )[:4]

    featured_staff = StaffMember.objects.filter(
        is_active=True, is_featured=True
    ).order_by("display_order", "name")[:4]
    if not featured_staff.exists():
        featured_staff = StaffMember.objects.filter(is_active=True).order_by(
            "display_order", "name"
        )[:4]

    context = {
        "featured_services": featured_services,
        "popular_services": popular_services,
        "categories": categories,
        "featured_staff": featured_staff,
    }
    return render(request, "core/home.html", context)


def about(request):
    """Salon introduction, mission, hygiene standards, and team preview."""
    staff_members = StaffMember.objects.filter(is_active=True).order_by(
        "display_order", "name"
    )[:4]
    service_count = Service.objects.filter(is_active=True).count()
    category_count = ServiceCategory.objects.filter(is_active=True).count()
    staff_count = StaffMember.objects.filter(is_active=True).count()
    context = {
        "staff_members": staff_members,
        "service_count": service_count,
        "category_count": category_count,
        "staff_count": staff_count,
    }
    return render(request, "core/about.html", context)


def contact(request):
    """Contact page with salon details, configurable map, and database-backed inquiry form."""
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Thank you for reaching out! Your message has been received and our team will respond shortly.",
            )
            return redirect("core:contact")
        messages.error(
            request,
            "Please review the highlighted fields and try submitting your message again.",
        )
    else:
        initial = {}
        if request.user.is_authenticated:
            full_name = request.user.get_full_name().strip()
            if full_name:
                initial["name"] = full_name
            if request.user.email:
                initial["email"] = request.user.email
        form = ContactForm(initial=initial)

    return render(request, "core/contact.html", {"form": form})


def error_403(request, exception=None):
    return render(request, "403.html", status=403)


def error_404(request, exception=None):
    return render(request, "404.html", status=404)


def error_500(request):
    return render(request, "500.html", status=500)
