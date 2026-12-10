from django.urls import path
from . import views

app_name = "reports"

urlpatterns = [
    path("", views.ReportsHomeView.as_view(), name="home"),
    path("operations-pdf/", views.FarmOperationsReportPDFView.as_view(), name="operations_pdf"),
    path("comprehensive-excel/", views.ComprehensiveExcelReportView.as_view(), name="comprehensive_excel"),
    path("audit-logs-export/", views.AuditLogCSVExportView.as_view(), name="audit_logs_export"),

    # Preserved existing URLs for backward compatibility
    path("excel/", views.FarmerWiseReportExcelView.as_view(), name="excel"),
    path("pdf/", views.CropWiseReportPDFView.as_view(), name="pdf"),
]
