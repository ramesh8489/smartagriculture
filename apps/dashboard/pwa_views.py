import os
from django.conf import settings
from django.http import HttpResponse, Http404
from django.views.generic import TemplateView


def service_worker_view(request):
    """Serves the service worker script with root scope ('/')."""
    sw_path = os.path.join(settings.BASE_DIR, "static", "js", "sw.js")
    try:
        with open(sw_path, "r", encoding="utf-8") as f:
            content = f.read()
        response = HttpResponse(content, content_type="application/javascript")
        response["Service-Worker-Allowed"] = "/"
        response["Cache-Control"] = "no-cache, no-store, must-revalidate"
        return response
    except FileNotFoundError:
        raise Http404("Service worker file not found")


def manifest_view(request):
    """Serves the Web App Manifest with correct MIME type."""
    manifest_path = os.path.join(settings.BASE_DIR, "static", "manifest.json")
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            content = f.read()
        return HttpResponse(content, content_type="application/manifest+json")
    except FileNotFoundError:
        raise Http404("Manifest file not found")


class OfflineView(TemplateView):
    """Offline fallback page served when network connectivity is lost."""
    template_name = "offline.html"
