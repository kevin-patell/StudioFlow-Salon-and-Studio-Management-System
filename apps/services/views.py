from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Service, ServiceCategory


def service_list(request):
    """Display active salon services grouped and filterable by category or keyword."""
    categories = ServiceCategory.objects.filter(is_active=True).order_by(
        "display_order", "name"
    )
    active_category_slug = request.GET.get("category", "").strip()
    search_query = request.GET.get("q", "").strip()

    services = Service.objects.filter(is_active=True, category__is_active=True).select_related(
        "category"
    )

    active_category = None
    if active_category_slug:
        active_category = get_object_or_404(
            ServiceCategory, slug=active_category_slug, is_active=True
        )
        services = services.filter(category=active_category)

    if search_query:
        services = services.filter(
            Q(name__icontains=search_query)
            | Q(short_description__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(category__name__icontains=search_query)
        )

    # Group services by category for clean editorial rendering
    grouped_services = []
    if active_category:
        grouped_services.append((active_category, list(services)))
    else:
        cat_map = {}
        for svc in services:
            cat_map.setdefault(svc.category, []).append(svc)
        grouped_services = list(cat_map.items())

    context = {
        "categories": categories,
        "active_category": active_category,
        "search_query": search_query,
        "services": services,
        "grouped_services": grouped_services,
        "total_count": services.count(),
    }
    return render(request, "services/service_list.html", context)


def service_detail(request, slug):
    """Show full details, specialists, and booking link for a specific service."""
    service = get_object_or_404(
        Service.objects.select_related("category"),
        slug=slug,
        is_active=True,
    )
    specialists = service.staff_members.filter(is_active=True).order_by(
        "display_order", "name"
    )
    related_services = (
        Service.objects.filter(category=service.category, is_active=True)
        .exclude(pk=service.pk)
        .order_by("name")[:3]
    )

    context = {
        "service": service,
        "specialists": specialists,
        "related_services": related_services,
    }
    return render(request, "services/service_detail.html", context)
