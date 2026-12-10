from datetime import date
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse

from apps.farmers.models import Farmer, Farm, AuditLog
from apps.crops.models import Crop, CropCycle
from apps.inventory.models import InventoryItem
from apps.sales.models import Sale, Buyer


class ReportsAndExportTests(TestCase):
    def setUp(self):
        self.farmer = Farmer.objects.create_user(
            username="rep_farmer",
            password="testpass123",
            district="Nashik",
            state="Maharashtra",
            role="farmer",
        )
        self.officer = Farmer.objects.create_user(
            username="rep_officer",
            password="testpass123",
            role="officer",
        )
        self.farm = Farm.objects.create(
            farmer=self.farmer,
            name="Sunrise Farm",
            area_in_acres=Decimal("10.00"),
            district="Nashik",
            state="Maharashtra",
        )
        self.crop = Crop.objects.create(
            name="Onion Agrifound Dark Red",
            category="vegetable",
            average_duration_days=100,
        )
        self.cycle = CropCycle.objects.create(
            farmer=self.farmer,
            farm=self.farm,
            crop=self.crop,
            area_planted_acres=Decimal("4.00"),
            planned_sowing_date=date.today(),
            status="growing",
        )
        self.item = InventoryItem.objects.create(
            farmer=self.farmer,
            name="Potash Soluble Fertilizer",
            category="fertilizer",
            unit="kg",
            minimum_threshold=Decimal("20.00"),
            unit_cost_estimate=Decimal("95.00"),
        )
        self.buyer = Buyer.objects.create(
            farmer=self.farmer,
            name="Mandi Wholesale Agency",
            phone_number="9876543210",
        )
        self.sale = Sale.objects.create(
            farmer=self.farmer,
            buyer=self.buyer,
            crop=self.crop,
            quantity_kg=Decimal("500.00"),
            price_per_kg=Decimal("32.00"),
            amount_paid=Decimal("16000.00"),
            sale_date=date.today(),
        )

        self.client_farmer = Client()
        self.client_farmer.login(username="rep_farmer", password="testpass123")

        self.client_officer = Client()
        self.client_officer.login(username="rep_officer", password="testpass123")

    def test_reports_home_view(self):
        response = self.client_farmer.get(reverse("reports:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Farm Operations Master PDF")
        self.assertContains(response, "Full Excel/CSV Ledger")

    def test_farm_operations_pdf_download(self):
        """Generates valid multi-page PDF and writes an audit log entry."""
        initial_logs = AuditLog.objects.filter(action="EXPORT").count()
        response = self.client_farmer.get(reverse("reports:operations_pdf"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertIn("attachment; filename=", response["Content-Disposition"])
        # Standard PDF magic header
        self.assertTrue(response.content.startswith(b"%PDF"))
        # Verify audit log was recorded
        self.assertEqual(AuditLog.objects.filter(action="EXPORT").count(), initial_logs + 1)

    def test_comprehensive_excel_csv_download(self):
        """Generates multi-section CSV with farmer's data."""
        response = self.client_farmer.get(reverse("reports:comprehensive_excel"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/csv")
        content = response.content.decode("utf-8")

        self.assertIn("FARM MANAGEMENT SYSTEM - FULL OPERATIONAL AUDIT", content)
        self.assertIn("Sunrise Farm", content)
        self.assertIn("Onion Agrifound Dark Red", content)
        self.assertIn("Potash Soluble Fertilizer", content)

    def test_preserved_pdf_and_excel_views(self):
        """Preserved backward-compatible routes return valid files."""
        # PDF
        resp_pdf = self.client_farmer.get(reverse("reports:pdf"))
        self.assertEqual(resp_pdf.status_code, 200)
        self.assertEqual(resp_pdf["Content-Type"], "application/pdf")

        # Excel/CSV
        resp_csv = self.client_farmer.get(reverse("reports:excel"))
        self.assertEqual(resp_csv.status_code, 200)
        self.assertEqual(resp_csv["Content-Type"], "text/csv")

    def test_audit_logs_csv_export_permissions(self):
        """Standard farmer is denied access (403), officer has access (200)."""
        url = reverse("reports:audit_logs_export")

        # Farmer denied
        resp_farmer = self.client_farmer.get(url)
        self.assertEqual(resp_farmer.status_code, 403)

        # Officer allowed
        resp_officer = self.client_officer.get(url)
        self.assertEqual(resp_officer.status_code, 200)
        self.assertEqual(resp_officer["Content-Type"], "text/csv")
        self.assertIn("Timestamp,Action,User,Model", resp_officer.content.decode("utf-8"))

    def test_unauthenticated_user_redirected(self):
        anonymous = Client()
        resp = anonymous.get(reverse("reports:home"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("farmers:login"), resp.url)
