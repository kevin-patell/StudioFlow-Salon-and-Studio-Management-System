from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied


def staff_required(view_func):
    """Redirect anonymous users to login and return HTTP 403 for non-staff accounts."""

    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not (request.user.is_staff or request.user.is_superuser):
            raise PermissionDenied("Salon staff permissions are required to access the dashboard.")
        return view_func(request, *args, **kwargs)

    return _wrapped
