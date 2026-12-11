from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from apps.dashboard.pwa_views import service_worker_view, manifest_view, OfflineView

urlpatterns = [
    # Language Switcher (English / Tamil)
    path("i18n/", include("django.conf.urls.i18n")),

    # PWA Endpoints
    path("sw.js", service_worker_view, name="pwa_sw"),
    path("manifest.json", manifest_view, name="pwa_manifest"),
    path("offline/", OfflineView.as_view(), name="pwa_offline"),

    path("admin/", admin.site.urls),
    path("", include("apps.dashboard.urls")),
    path("farmers/", include("apps.farmers.urls")),
    path("crops/", include("apps.crops.urls")),
    path("weather/", include("apps.weather.urls")),
    path("disease/", include("apps.disease.urls")),
    path("irrigation/", include("apps.irrigation.urls")),
    path("market/", include("apps.market.urls")),
    path("sales/", include("apps.sales.urls")),
    path("inventory/", include("apps.inventory.urls")),
    path("analytics/", include("apps.analytics.urls")),
    path("assistant/", include("apps.assistant.urls")),
    path("alerts/", include("apps.alerts.urls")),
    path("reports/", include("apps.reports.urls")),
    path("recommend/", include("apps.recommendation.urls")),
    path("schemes/", include("apps.schemes.urls")),
    path("soil/", include("apps.soil.urls")),
    path("operations/", include("apps.operations.urls")),
    path("marketplace/", include("apps.marketplace.urls")),
    path("livestock/", include("apps.livestock.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
