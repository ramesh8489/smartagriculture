from django.urls import path
from . import views

app_name = "marketplace"

urlpatterns = [
    path("", views.MarketplaceHomeView.as_view(), name="list"),
    path("sell/", views.HarvestListingCreateView.as_view(), name="sell"),
    path("<int:pk>/order/", views.PlaceOrderView.as_view(), name="order"),
    path("orders/<int:pk>/status/", views.OrderStatusUpdateView.as_view(), name="order_status"),
]
