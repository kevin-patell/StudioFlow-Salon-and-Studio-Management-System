"""URL configuration for the StudioFlow project."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.core.urls")),
    path("accounts/", include("apps.accounts.urls")),
    path("services/", include("apps.services.urls")),
    path("staff/", include("apps.staff.urls")),
    path("appointments/", include("apps.appointments.urls")),
    path("customers/", include("apps.customers.urls")),
    path("dashboard/", include("apps.dashboard.urls")),
]

# Custom error handlers (active when DEBUG=False)
handler403 = "apps.core.views.error_403"
handler404 = "apps.core.views.error_404"
handler500 = "apps.core.views.error_500"

# Serve uploaded media files during local development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
