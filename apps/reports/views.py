import csv
import io
from datetime import date
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.views.generic import TemplateView, View

from apps.farmers.permissions import OfficerRequiredMixin, get_client_ip
from apps.farmers.models import log_activity, Farmer, Farm
from apps.crops.models import CropCycle
from apps.sales.models import Sale
from .services import (
    generate_farm_operations_pdf,
    generate_comprehensive_csv_export,
    generate_audit_logs_csv_export,
)


class ReportsHomeView(LoginRequiredMixin, TemplateView):
    template_name = "reports/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        ctx["is_officer"] = getattr(user, "is_officer_user", False) or user.is_staff or user.is_superuser
        ctx["is_admin"] = getattr(user, "is_admin_user", False) or user.is_staff or user.is_superuser
        return ctx


class FarmOperationsReportPDFView(LoginRequiredMixin, View):
    """
    Downloads formal multi-page A4 PDF report covering land holdings,
    crops, input inventory, and harvest sales.
    """

    def get(self, request):
        pdf_bytes = generate_farm_operations_pdf(request.user)
        filename = f"farm_operations_report_{request.user.username}_{date.today().isoformat()}.pdf"
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'

        log_activity(
            user=request.user,
            action="EXPORT",
            model_name="FarmOperationsReport",
            details="Downloaded Farm Operations Master PDF Report",
            ip_address=get_client_ip(request),
        )
        return response


class ComprehensiveExcelReportView(LoginRequiredMixin, View):
    """
    Downloads comprehensive multi-section CSV/Excel spreadsheet of all
    farmer operations, crops, sales, and inventory.
    """

    def get(self, request):
        csv_bytes = generate_comprehensive_csv_export(request.user)
        filename = f"farm_full_operations_{request.user.username}_{date.today().isoformat()}.csv"
        response = HttpResponse(csv_bytes, content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'

        log_activity(
            user=request.user,
            action="EXPORT",
            model_name="ComprehensiveOperationsReport",
            details="Downloaded Comprehensive CSV/Excel Farm Ledger",
            ip_address=get_client_ip(request),
        )
        return response


class AuditLogCSVExportView(OfficerRequiredMixin, View):
    """
    Exports system activity and security audit trail for Administrators and Officers.
    """

    def get(self, request):
        csv_bytes = generate_audit_logs_csv_export()
        filename = f"system_audit_logs_{date.today().isoformat()}.csv"
        response = HttpResponse(csv_bytes, content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'

        log_activity(
            user=request.user,
            action="EXPORT",
            model_name="AuditLog",
            details="Exported system security audit logs",
            ip_address=get_client_ip(request),
        )
        return response


# Preserved existing routes for backward compatibility
class FarmerWiseReportExcelView(LoginRequiredMixin, View):
    """Excel (CSV, Excel-compatible) export of this farmer's crop cycles and sales."""

    def get(self, request):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="farmer_report.csv"'
        writer = csv.writer(response)

        writer.writerow(["=== Crop Cycles ==="])
        writer.writerow(["Crop", "Farm", "Status", "Sown", "Harvested", "Yield (kg)"])
        for c in CropCycle.objects.filter(farmer=request.user):
            writer.writerow([
                c.crop.name, c.farm.name, c.status, c.actual_sowing_date,
                c.actual_harvest_date, c.yield_quantity_kg
            ])

        writer.writerow([])
        writer.writerow(["=== Sales ==="])
        writer.writerow(["Crop", "Buyer", "Quantity (kg)", "Price/kg", "Total", "Date", "Status"])
        for s in Sale.objects.filter(farmer=request.user):
            writer.writerow([
                s.crop.name, s.buyer.name, s.quantity_kg, s.price_per_kg,
                s.total_amount, s.sale_date, s.payment_status
            ])

        log_activity(
            user=request.user,
            action="EXPORT",
            model_name="CropCycle",
            details="Exported farmer-wise crop and sales CSV",
            ip_address=get_client_ip(request),
        )
        return response


class CropWiseReportPDFView(LoginRequiredMixin, View):
    """PDF summary report, crop-wise, for this farmer."""

    def get(self, request):
        cycles = CropCycle.objects.filter(farmer=request.user).select_related("crop", "farm")

        try:
            from reportlab.pdfgen import canvas
            from reportlab.lib.pagesizes import A4

            buffer = io.BytesIO()
            p = canvas.Canvas(buffer, pagesize=A4)
            y = 800
            p.setFont("Helvetica-Bold", 16)
            p.drawString(50, y, "Crop-wise Report")
            y -= 20
            p.setFont("Helvetica", 10)
            p.drawString(50, y, f"Farmer: {request.user.get_full_name() or request.user.username}")
            y -= 30

            p.setFont("Helvetica-Bold", 10)
            p.drawString(50, y, "Crop")
            p.drawString(160, y, "Farm")
            p.drawString(280, y, "Status")
            p.drawString(360, y, "Sown")
            p.drawString(440, y, "Yield(kg)")
            y -= 15
            p.line(50, y, 550, y)
            y -= 15

            p.setFont("Helvetica", 9)
            for c in cycles:
                if y < 60:
                    p.showPage()
                    y = 800
                p.drawString(50, y, str(c.crop.name)[:18])
                p.drawString(160, y, str(c.farm.name)[:18])
                p.drawString(280, y, c.status)
                p.drawString(360, y, str(c.actual_sowing_date or "-"))
                p.drawString(440, y, str(c.yield_quantity_kg or "-"))
                y -= 15

            p.showPage()
            p.save()
            buffer.seek(0)
            response = HttpResponse(buffer, content_type="application/pdf")
            response["Content-Disposition"] = 'attachment; filename="crop_report.pdf"'

            log_activity(
                user=request.user,
                action="EXPORT",
                model_name="CropCycle",
                details="Exported crop-wise PDF report",
                ip_address=get_client_ip(request),
            )
            return response
        except ImportError:
            response = HttpResponse(content_type="text/plain")
            response.write("Install `reportlab` to generate PDF reports.\n\n")
            for c in cycles:
                response.write(f"{c.crop.name} | {c.farm.name} | {c.status} | yield={c.yield_quantity_kg}\n")
            return response
