from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.appointments.models import Appointment
from apps.core.models import ContactMessage
from apps.customers.models import CustomerProfile
from apps.services.models import Service
from apps.staff.models import StaffMember

from .decorators import staff_required
from .forms import ServiceManageForm, StaffManageForm


@staff_required
def index(request):
    """Salon management overview with key operational metrics and recent activity."""
    today = timezone.localdate()
    appointments_qs = Appointment.objects.select_related("service", "preferred_staff")

    upcoming_appointments = appointments_qs.filter(
        preferred_date__gte=today
    ).exclude(status=Appointment.STATUS_CANCELLED).order_by(
        "preferred_date", "preferred_time"
    )[:6]

    recent_messages = ContactMessage.objects.order_by("-created_at")[:5]

    context = {
        "total_appointments": Appointment.objects.count(),
        "pending_appointments": Appointment.objects.filter(
            status=Appointment.STATUS_PENDING
        ).count(),
        "confirmed_appointments": Appointment.objects.filter(
            status=Appointment.STATUS_CONFIRMED
        ).count(),
        "active_services": Service.objects.filter(is_active=True).count(),
        "active_staff": StaffMember.objects.filter(is_active=True).count(),
        "total_customers": CustomerProfile.objects.filter(
            user__is_staff=False, user__is_superuser=False
        ).count(),
        "unread_messages": ContactMessage.objects.filter(is_read=False).count(),
        "upcoming_appointments": upcoming_appointments,
        "recent_messages": recent_messages,
        "active_nav": "overview",
    }
    return render(request, "dashboard/index.html", context)


@staff_required
def appointments_manage(request):
    """Filterable list of appointment requests with quick status controls."""
    status_filter = request.GET.get("status", "").strip()
    search_query = request.GET.get("q", "").strip()

    appointments = Appointment.objects.select_related(
        "service", "service__category", "preferred_staff"
    )
    valid_statuses = {choice[0] for choice in Appointment.STATUS_CHOICES}
    if status_filter in valid_statuses:
        appointments = appointments.filter(status=status_filter)
    else:
        status_filter = ""

    if search_query:
        appointments = appointments.filter(
            Q(reference_code__icontains=search_query)
            | Q(full_name__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(service__name__icontains=search_query)
        )

    context = {
        "appointments": appointments,
        "status_filter": status_filter,
        "search_query": search_query,
        "status_choices": Appointment.STATUS_CHOICES,
        "active_nav": "appointments",
    }
    return render(request, "dashboard/appointments.html", context)


@staff_required
@require_POST
def appointment_update_status(request, pk):
    """Update an appointment status from the dashboard."""
    appointment = get_object_or_404(Appointment, pk=pk)
    new_status = request.POST.get("status", "").strip()
    valid_statuses = {choice[0] for choice in Appointment.STATUS_CHOICES}

    if new_status in valid_statuses:
        appointment.status = new_status
        appointment.save(update_fields=["status", "updated_at"])
        messages.success(
            request,
            f"Appointment {appointment.reference_code} updated to {appointment.get_status_display()}.",
        )
    else:
        messages.error(request, "Invalid appointment status selected.")
    return redirect("dashboard:appointments")


@staff_required
def services_manage(request):
    """Manage all salon services including active/inactive offerings."""
    services = Service.objects.select_related("category").order_by(
        "category__display_order", "category__name", "name"
    )
    return render(
        request,
        "dashboard/services.html",
        {"services": services, "active_nav": "services"},
    )


@staff_required
def service_create(request):
    """Create a new salon service from the management dashboard."""
    if request.method == "POST":
        form = ServiceManageForm(request.POST, request.FILES)
        if form.is_valid():
            svc = form.save()
            messages.success(request, f'Service "{svc.name}" has been created.')
            return redirect("dashboard:services")
        messages.error(request, "Please correct the errors below.")
    else:
        form = ServiceManageForm()
    return render(
        request,
        "dashboard/service_form.html",
        {"form": form, "form_title": "Add New Service", "active_nav": "services"},
    )


@staff_required
def service_edit(request, pk):
    """Edit an existing salon service."""
    service = get_object_or_404(Service, pk=pk)
    if request.method == "POST":
        form = ServiceManageForm(request.POST, request.FILES, instance=service)
        if form.is_valid():
            svc = form.save()
            messages.success(request, f'Service "{svc.name}" has been updated.')
            return redirect("dashboard:services")
        messages.error(request, "Please correct the errors below.")
    else:
        form = ServiceManageForm(instance=service)
    return render(
        request,
        "dashboard/service_form.html",
        {
            "form": form,
            "service": service,
            "form_title": f"Edit Service: {service.name}",
            "active_nav": "services",
        },
    )


@staff_required
@require_POST
def service_toggle(request, pk):
    """Toggle active visibility of a service."""
    service = get_object_or_404(Service, pk=pk)
    service.is_active = not service.is_active
    service.save(update_fields=["is_active", "updated_at"])
    state = "activated" if service.is_active else "hidden"
    messages.info(request, f'Service "{service.name}" has been {state}.')
    return redirect("dashboard:services")


@staff_required
def staff_manage(request):
    """List and manage salon staff profiles."""
    staff_members = StaffMember.objects.prefetch_related("services").order_by(
        "display_order", "name"
    )
    return render(
        request,
        "dashboard/staff.html",
        {"staff_members": staff_members, "active_nav": "staff"},
    )


@staff_required
def staff_create(request):
    """Add a new staff member profile."""
    if request.method == "POST":
        form = StaffManageForm(request.POST, request.FILES)
        if form.is_valid():
            member = form.save()
            messages.success(request, f'Staff profile "{member.name}" has been added.')
            return redirect("dashboard:staff")
        messages.error(request, "Please correct the errors below.")
    else:
        form = StaffManageForm()
    return render(
        request,
        "dashboard/staff_form.html",
        {"form": form, "form_title": "Add Staff Member", "active_nav": "staff"},
    )


@staff_required
def staff_edit(request, pk):
    """Edit an existing staff member profile."""
    member = get_object_or_404(StaffMember, pk=pk)
    if request.method == "POST":
        form = StaffManageForm(request.POST, request.FILES, instance=member)
        if form.is_valid():
            member = form.save()
            messages.success(request, f'Staff profile "{member.name}" has been updated.')
            return redirect("dashboard:staff")
        messages.error(request, "Please correct the errors below.")
    else:
        form = StaffManageForm(instance=member)
    return render(
        request,
        "dashboard/staff_form.html",
        {
            "form": form,
            "member": member,
            "form_title": f"Edit Staff: {member.name}",
            "active_nav": "staff",
        },
    )


@staff_required
@require_POST
def staff_toggle(request, pk):
    """Toggle active visibility of a staff member."""
    member = get_object_or_404(StaffMember, pk=pk)
    member.is_active = not member.is_active
    member.save(update_fields=["is_active"])
    state = "activated" if member.is_active else "deactivated"
    messages.info(request, f'Staff profile "{member.name}" has been {state}.')
    return redirect("dashboard:staff")


@staff_required
def customers_manage(request):
    """Display registered customer profiles."""
    customers = (
        CustomerProfile.objects.select_related("user", "preferred_stylist")
        .filter(user__is_staff=False, user__is_superuser=False)
        .order_by("-created_at")
    )
    return render(
        request,
        "dashboard/customers.html",
        {"customers": customers, "active_nav": "customers"},
    )


@staff_required
def messages_manage(request):
    """Review customer contact inquiries."""
    contact_messages = ContactMessage.objects.order_by("-created_at")
    return render(
        request,
        "dashboard/messages.html",
        {"contact_messages": contact_messages, "active_nav": "messages"},
    )


@staff_required
@require_POST
def message_toggle_read(request, pk):
    """Mark a contact message as read or unread."""
    msg = get_object_or_404(ContactMessage, pk=pk)
    msg.is_read = not msg.is_read
    msg.save(update_fields=["is_read"])
    status_label = "read" if msg.is_read else "unread"
    messages.info(request, f'Message from {msg.name} marked as {status_label}.')
    return redirect("dashboard:messages")


@staff_required
@require_POST
def message_delete(request, pk):
    """Delete a contact message."""
    msg = get_object_or_404(ContactMessage, pk=pk)
    sender = msg.name
    msg.delete()
    messages.info(request, f"Deleted message from {sender}.")
    return redirect("dashboard:messages")
