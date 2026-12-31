from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from apps.appointments.models import Appointment

from .forms import CustomerProfileForm
from .models import CustomerProfile


@login_required
def profile_view(request):
    """Display and update the authenticated customer's profile."""
    profile, _ = CustomerProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = CustomerProfileForm(request.POST, instance=profile, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully.")
            return redirect("customers:profile")
        messages.error(request, "Please check the fields below and try again.")
    else:
        form = CustomerProfileForm(instance=profile, user=request.user)

    recent_appointments = (
        Appointment.objects.filter(customer=request.user)
        .select_related("service", "preferred_staff")
        .order_by("-preferred_date", "-preferred_time")[:5]
    )

    context = {
        "form": form,
        "profile": profile,
        "recent_appointments": recent_appointments,
    }
    return render(request, "customers/profile.html", context)
