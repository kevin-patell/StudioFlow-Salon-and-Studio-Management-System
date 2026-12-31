from django.contrib import messages
from django.contrib.auth import login, logout
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import UserLoginForm, UserRegistrationForm


def register_view(request):
    """Register a new customer account and sign the user in."""
    if request.user.is_authenticated:
        return redirect("core:home")

    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                f"Welcome to StudioFlow, {user.first_name or user.username}! Your account has been created.",
            )
            return redirect("core:home")
        messages.error(request, "Please correct the errors below to finish creating your account.")
    else:
        form = UserRegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


def login_view(request):
    """Authenticate an existing user with safe redirect handling."""
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect("dashboard:index")
        return redirect("core:home")

    next_url = request.POST.get("next") or request.GET.get("next") or ""

    if request.method == "POST":
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")

            if next_url and url_has_allowed_host_and_scheme(
                url=next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)

            if user.is_staff or user.is_superuser:
                return redirect("dashboard:index")
            return redirect(reverse("core:home"))
        messages.error(request, "Invalid username or password. Please try again.")
    else:
        form = UserLoginForm(request)

    return render(request, "accounts/login.html", {"form": form, "next": next_url})


@require_POST
def logout_view(request):
    """Sign out the current user via CSRF-protected POST request."""
    logout(request)
    messages.info(request, "You have been signed out. See you again soon!")
    return redirect("core:home")
