from django.conf import settings


def salon_settings(request):
    """Expose editable salon metadata to all Django templates."""
    return {"salon": settings.SALON_SETTINGS}
