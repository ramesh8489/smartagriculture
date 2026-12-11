from django.urls import path
from . import views

app_name = "livestock"

urlpatterns = [
    path("", views.LivestockHubView.as_view(), name="hub"),
    path("groups/add/", views.LivestockGroupCreateView.as_view(), name="group_add"),
    path("groups/<int:pk>/delete/", views.LivestockGroupDeleteView.as_view(), name="group_delete"),
    path("yield/add/", views.DailyYieldLogCreateView.as_view(), name="yield_add"),
    path("vaccines/add/", views.VaccinationCreateView.as_view(), name="vaccine_add"),
    path("vaccines/<int:pk>/complete/", views.VaccinationCompleteView.as_view(), name="vaccine_complete"),
]
