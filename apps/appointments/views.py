from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.services.models import Service
from apps.staff.models import StaffMember

from .forms import AppointmentRequestForm
from .models import Appointment


def appointment_create(request):
    """Display and process appointment booking requests with optional pre-selection."""
    active_services = list(
        Service.objects.filter(is_active=True, category__is_active=True).select_related(
            "category"
        )
    )
    service_meta = {
        str(svc.pk): {
            "name": svc.name,
            "category": svc.category.name,
            "price": f"{svc.price:.2f}",
            "duration": svc.formatted_duration,
        }
        for svc in active_services
    }

    if request.method == "POST":
        form = AppointmentRequestForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            if request.user.is_authenticated:
                appointment.customer = request.user
            appointment.save()
            request.session["last_appointment_ref"] = appointment.reference_code
            messages.success(
                request,
                f"Your appointment request ({appointment.reference_code}) has been submitted!",
            )
            return redirect(
                "appointments:success",
                reference_code=appointment.reference_code,
            )
        messages.error(
            request,
            "Please fix the highlighted errors below to complete your appointment request.",
        )
    else:
        initial = {}
        service_slug = request.GET.get("service", "").strip()
        staff_slug = request.GET.get("staff", "").strip()

        if service_slug:
            svc = Service.objects.filter(slug=service_slug, is_active=True).first()
            if svc:
                initial["service"] = svc
        if staff_slug:
            member = StaffMember.objects.filter(slug=staff_slug, is_active=True).first()
            if member:
                initial["preferred_staff"] = member

        if request.user.is_authenticated:
            full_name = request.user.get_full_name().strip()
            if full_name:
                initial["full_name"] = full_name
            if request.user.email:
                initial["email"] = request.user.email
            profile = getattr(request.user, "customer_profile", None)
            if profile and profile.phone:
                initial["phone"] = profile.phone
            if "preferred_staff" not in initial and profile and profile.preferred_stylist:
                initial["preferred_staff"] = profile.preferred_stylist

        form = AppointmentRequestForm(initial=initial)

    return render(
        request,
        "appointments/appointment_form.html",
        {"form": form, "service_meta": service_meta},
    )


def appointment_success(request, reference_code):
    """Show confirmation summary only to the requester session, owner, or staff."""
    appointment = get_object_or_404(
        Appointment.objects.select_related("service", "service__category", "preferred_staff"),
        reference_code=reference_code,
    )
    is_session_owner = request.session.get("last_appointment_ref") == appointment.reference_code
    is_account_owner = (
        request.user.is_authenticated and appointment.customer_id == request.user.id
    )
    is_salon_staff = request.user.is_authenticated and (
        request.user.is_staff or request.user.is_superuser
    )

    if not (is_session_owner or is_account_owner or is_salon_staff):
        raise PermissionDenied("You do not have permission to view this appointment confirmation.")

    return render(
        request,
        "appointments/appointment_success.html",
        {"appointment": appointment},
    )


@login_required
def my_appointments(request):
    """List appointments belonging to the signed-in customer."""
    appointments = (
        Appointment.objects.filter(customer=request.user)
        .select_related("service", "service__category", "preferred_staff")
        .order_by("-preferred_date", "-preferred_time")
    )
    return render(
        request,
        "appointments/my_appointments.html",
        {"appointments": appointments},
    )


@login_required
@require_POST
def cancel_appointment(request, reference_code):
    """Allow an authenticated customer to cancel their own pending/confirmed appointment."""
    appointment = get_object_or_404(
        Appointment,
        reference_code=reference_code,
        customer=request.user,
    )
    if appointment.can_cancel:
        appointment.status = Appointment.STATUS_CANCELLED
        appointment.save(update_fields=["status", "updated_at"])
        messages.info(
            request,
            f"Appointment {appointment.reference_code} has been cancelled.",
        )
    else:
        messages.warning(
            request,
            f"Appointment {appointment.reference_code} can no longer be cancelled.",
        )
    return redirect("appointments:my_list")
