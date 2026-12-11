from django.urls import path
from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.FarmerDashboardView.as_view(), name="home"),
    path("admin-overview/", views.AdminDashboardView.as_view(), name="admin_home"),
    path("integrations/", views.SystemIntegrationsView.as_view(), name="integrations"),
]
