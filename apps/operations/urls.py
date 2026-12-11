from django.urls import path
from . import views

app_name = "operations"

urlpatterns = [
    path("", views.OperationsHubView.as_view(), name="hub"),
    path("workers/add/", views.FarmWorkerCreateView.as_view(), name="worker_add"),
    path("labor/add/", views.LaborLogCreateView.as_view(), name="labor_add"),
    path("equipment/add/", views.EquipmentCreateView.as_view(), name="equipment_add"),
    path("equipment/usage/add/", views.EquipmentUsageCreateView.as_view(), name="usage_add"),
]
