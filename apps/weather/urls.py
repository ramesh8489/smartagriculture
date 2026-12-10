from django.urls import path
from . import views

app_name = "weather"

urlpatterns = [
    path("", views.WeatherListView.as_view(), name="list"),
    path("refresh/<int:farm_id>/", views.WeatherRefreshView.as_view(), name="refresh"),
    path("alerts/<int:alert_id>/dismiss/", views.WeatherAlertDismissView.as_view(), name="alert_dismiss"),
]
