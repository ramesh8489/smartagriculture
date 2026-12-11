from django.urls import path
from . import views

app_name = "soil"

urlpatterns = [
    path("", views.SoilReportListView.as_view(), name="list"),
    path("add/", views.SoilReportCreateView.as_view(), name="add"),
    path("<int:pk>/", views.SoilReportDetailView.as_view(), name="detail"),
    path("<int:pk>/delete/", views.SoilReportDeleteView.as_view(), name="delete"),
]
