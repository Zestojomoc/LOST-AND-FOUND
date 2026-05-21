from .models import SiteSettings


def site_settings(request):
    """Context processor that injects site settings into every template."""
    try:
        settings = SiteSettings.load()
    except Exception:
        settings = None
    return {'site_settings': settings}
