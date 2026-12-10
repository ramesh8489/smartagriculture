from django.urls import path
from . import views

app_name = "market"

urlpatterns = [
    path("", views.MarketPriceListView.as_view(), name="price_list"),
    path("compare/", views.PriceComparisonView.as_view(), name="comparison"),
    path("trend/", views.PriceTrendView.as_view(), name="trend"),
    path("alerts/", views.PriceAlertListView.as_view(), name="alert_list"),
    path("alerts/new/", views.PriceAlertCreateView.as_view(), name="alert_create"),
    path("alerts/<int:pk>/delete/", views.PriceAlertDeleteView.as_view(), name="alert_delete"),
    path("alerts/<int:pk>/toggle/", views.PriceAlertToggleView.as_view(), name="alert_toggle"),
]
