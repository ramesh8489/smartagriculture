from django.urls import path
from . import views

app_name = "disease"

urlpatterns = [
    path("library/", views.DiseaseLibraryView.as_view(), name="library"),
    path("library/<int:pk>/", views.DiseaseDetailView.as_view(), name="disease_detail"),
    path("scan/", views.DiseaseScanCreateView.as_view(), name="scan_new"),
    path("scan/<int:pk>/result/", views.DiseaseScanResultView.as_view(), name="scan_result"),
    path("scan/<int:pk>/delete/", views.DiseaseScanDeleteView.as_view(), name="scan_delete"),
    path("scan/history/", views.DiseaseScanHistoryView.as_view(), name="scan_history"),
]
