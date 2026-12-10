from decimal import Decimal
from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from apps.crops.models import Crop, CropCycle
from apps.farmers.models import Farmer, Farm
from apps.analytics.models import Expense
from .models import Buyer, Sale, Invoice, Customer
from .business_services import (
    get_farm_financial_summary,
    generate_invoice_pdf,
    generate_financial_pdf_report,
    generate_financial_excel_csv,
)


class SaleModelValidationAndIntegrityTests(TestCase):
    """Tests for quantity, price, unit, discount validations and invoice generation."""

    def setUp(self):
        self.farmer = Farmer.objects.create_user(
            username="seller_farmer", password="password123", phone_number="9876543201"
        )
        self.buyer = Buyer.objects.create(
            farmer=self.farmer,
            name="Apex Mandi Traders",
            phone_number="9988776655",
            company_name="Apex Agro Corp",
        )
        self.crop = Crop.objects.create(
            name="Tomato", category="vegetable", average_duration_days=90, water_requirement_mm=400
        )

    def test_customer_alias_works(self):
        self.assertEqual(Customer.objects.count(), 1)
        self.assertEqual(Customer.objects.first().name, "Apex Mandi Traders")

    def test_valid_sale_computes_correct_totals(self):
        sale = Sale.objects.create(
            farmer=self.farmer,
            buyer=self.buyer,
            crop=self.crop,
            quantity_kg=Decimal("500.00"),
            price_per_kg=Decimal("25.00"),
            discount_amount=Decimal("500.00"),
            amount_paid=Decimal("8000.00"),
            sale_date=date.today(),
        )

        # Subtotal: 500 * 25 = 12,500
        self.assertEqual(sale.subtotal, Decimal("12500.00"))
        # Total: 12,500 - 500 = 12,000
        self.assertEqual(sale.total_amount, Decimal("12000.00"))
        # Balance: 12,000 - 8,000 = 4,000
        self.assertEqual(sale.balance_due, Decimal("4000.00"))
        # Partial payment status
        self.assertEqual(sale.payment_status, "partial")
        # Quintals: 500 / 100 = 5.00
        self.assertEqual(sale.quantity_quintals, Decimal("5.00"))

    def test_full_payment_sets_paid_status(self):
        sale = Sale.objects.create(
            farmer=self.farmer,
            buyer=self.buyer,
            crop=self.crop,
            quantity_kg=Decimal("100.00"),
            price_per_kg=Decimal("20.00"),
            amount_paid=Decimal("2000.00"),
            sale_date=date.today(),
        )
        self.assertEqual(sale.total_amount, Decimal("2000.00"))
        self.assertEqual(sale.balance_due, Decimal("0.00"))
        self.assertEqual(sale.payment_status, "paid")

    def test_zero_or_negative_quantity_rejected(self):
        sale = Sale(
            farmer=self.farmer,
            buyer=self.buyer,
            crop=self.crop,
            quantity_kg=Decimal("0.00"),
            price_per_kg=Decimal("20.00"),
            sale_date=date.today(),
        )
        with self.assertRaises(ValidationError) as ctx:
            sale.clean()
        self.assertIn("quantity_kg", ctx.exception.message_dict)

    def test_zero_or_negative_price_rejected(self):
        sale = Sale(
            farmer=self.farmer,
            buyer=self.buyer,
            crop=self.crop,
            quantity_kg=Decimal("10.00"),
            price_per_kg=Decimal("-5.00"),
            sale_date=date.today(),
        )
        with self.assertRaises(ValidationError) as ctx:
            sale.clean()
        self.assertIn("price_per_kg", ctx.exception.message_dict)

    def test_amount_paid_exceeding_total_rejected(self):
        # Subtotal: 1000, Paid: 1500 (inconsistent!)
        sale = Sale(
            farmer=self.farmer,
            buyer=self.buyer,
            crop=self.crop,
            quantity_kg=Decimal("50.00"),
            price_per_kg=Decimal("20.00"),
            amount_paid=Decimal("1500.00"),
            sale_date=date.today(),
        )
        with self.assertRaises(ValidationError) as ctx:
            sale.clean()
        self.assertIn("amount_paid", ctx.exception.message_dict)

    def test_future_sale_date_rejected(self):
        sale = Sale(
            farmer=self.farmer,
            buyer=self.buyer,
            crop=self.crop,
            quantity_kg=Decimal("50.00"),
            price_per_kg=Decimal("20.00"),
            sale_date=date.today() + timedelta(days=5),
        )
        with self.assertRaises(ValidationError) as ctx:
            sale.clean()
        self.assertIn("sale_date", ctx.exception.message_dict)

    def test_invoice_creation_prevents_duplicate_invoices(self):
        sale = Sale.objects.create(
            farmer=self.farmer,
            buyer=self.buyer,
            crop=self.crop,
            quantity_kg=Decimal("100.00"),
            price_per_kg=Decimal("30.00"),
            sale_date=date.today(),
        )

        inv1, created1 = Invoice.objects.get_or_create(sale=sale)
        self.assertTrue(created1)
        self.assertTrue(inv1.invoice_number.startswith("INV-"))

        # Re-fetching does NOT create a duplicate
        inv2, created2 = Invoice.objects.get_or_create(sale=sale)
        self.assertFalse(created2)
        self.assertEqual(inv1.pk, inv2.pk)
        self.assertEqual(Invoice.objects.filter(sale=sale).count(), 1)


class BusinessProfitabilityAndReportingTests(TestCase):
    """Tests for Gross Profit, Net Profit, Expense classification, and Reports."""

    def setUp(self):
        self.farmer = Farmer.objects.create_user(
            username="biz_farmer", password="password123", phone_number="9876543202"
        )
        self.farm = Farm.objects.create(
            farmer=self.farmer, name="Sunshine Valley", district="Thanjavur", area_in_acres=Decimal("5.0")
        )
        self.buyer = Buyer.objects.create(
            farmer=self.farmer, name="Coimbatore Agro Merchants"
        )
        self.crop_paddy = Crop.objects.create(
            name="Rice (Paddy)", category="cereal", average_duration_days=120, water_requirement_mm=1200
        )
        self.cycle = CropCycle.objects.create(
            farmer=self.farmer,
            farm=self.farm,
            crop=self.crop_paddy,
            area_planted_acres=Decimal("3.0"),
            planned_sowing_date=date.today() - timedelta(days=90),
            status="harvested",
        )

        # Sales: 2,000 kg paddy @ ₹25/kg = ₹50,000 revenue
        self.sale = Sale.objects.create(
            farmer=self.farmer,
            buyer=self.buyer,
            crop=self.crop_paddy,
            crop_cycle=self.cycle,
            quantity_kg=Decimal("2000.00"),
            price_per_kg=Decimal("25.00"),
            amount_paid=Decimal("40000.00"),
            sale_date=date.today(),
        )

        # Direct Production Expenses:
        # Seeds: ₹4,000
        # Fertilizer: ₹6,000
        # Labor: ₹5,000
        # Total Direct = ₹15,000
        Expense.objects.create(
            farmer=self.farmer, crop=self.crop_paddy, crop_cycle=self.cycle,
            category="seeds", amount=Decimal("4000.00"), date=date.today() - timedelta(days=80)
        )
        Expense.objects.create(
            farmer=self.farmer, crop=self.crop_paddy, crop_cycle=self.cycle,
            category="fertilizer", amount=Decimal("6000.00"), date=date.today() - timedelta(days=60)
        )
        Expense.objects.create(
            farmer=self.farmer, crop=self.crop_paddy, crop_cycle=self.cycle,
            category="labor", amount=Decimal("5000.00"), date=date.today() - timedelta(days=30)
        )

        # Operating Overheads:
        # Transport: ₹3,000
        # Equipment/Fuel: ₹2,000
        # Total Operating = ₹5,000
        Expense.objects.create(
            farmer=self.farmer, crop=self.crop_paddy, crop_cycle=self.cycle,
            category="transport", amount=Decimal("3000.00"), date=date.today() - timedelta(days=5)
        )
        Expense.objects.create(
            farmer=self.farmer, crop=self.crop_paddy, crop_cycle=self.cycle,
            category="equipment", amount=Decimal("2000.00"), date=date.today() - timedelta(days=10)
        )

    def test_gross_and_net_profit_calculation(self):
        summary = get_farm_financial_summary(farmer=self.farmer)

        # Revenue = 50,000
        self.assertEqual(summary["total_gross_revenue"], Decimal("50000.00"))
        self.assertEqual(summary["total_amount_paid"], Decimal("40000.00"))
        self.assertEqual(summary["total_receivables"], Decimal("10000.00"))

        # Direct Costs = 4,000 + 6,000 + 5,000 = 15,000
        self.assertEqual(summary["direct_expenses"], Decimal("15000.00"))

        # Gross Profit = 50,000 - 15,000 = 35,000
        self.assertEqual(summary["gross_profit"], Decimal("35000.00"))
        # Gross Margin = (35,000 / 50,000) * 100 = 70.0%
        self.assertEqual(summary["gross_profit_margin_pct"], 70.0)

        # Operating Overheads = 3,000 + 2,000 = 5,000
        self.assertEqual(summary["operating_expenses"], Decimal("5000.00"))
        # Total Costs = 15,000 + 5,000 = 20,000
        self.assertEqual(summary["total_expenses"], Decimal("20000.00"))

        # Net Profit = 50,000 - 20,000 = 30,000
        self.assertEqual(summary["net_profit"], Decimal("30000.00"))
        # Net Margin = (30,000 / 50,000) * 100 = 60.0%
        self.assertEqual(summary["net_profit_margin_pct"], 60.0)

        # Crop-wise Breakdown
        self.assertEqual(len(summary["crop_performance"]), 1)
        cp = summary["crop_performance"][0]
        self.assertEqual(cp["crop"], self.crop_paddy)
        self.assertEqual(cp["net_profit"], Decimal("30000.00"))

    def test_pdf_invoice_generator_returns_valid_pdf_stream(self):
        invoice, _ = Invoice.objects.get_or_create(sale=self.sale)
        pdf_bytes = generate_invoice_pdf(invoice)
        self.assertTrue(isinstance(pdf_bytes, bytes))
        self.assertTrue(pdf_bytes.startswith(b"%PDF"))

    def test_pdf_financial_report_generator_returns_valid_pdf(self):
        summary = get_farm_financial_summary(farmer=self.farmer)
        pdf_bytes = generate_financial_pdf_report(self.farmer, summary)
        self.assertTrue(pdf_bytes.startswith(b"%PDF"))

    def test_excel_csv_financial_report_contains_all_sections(self):
        summary = get_farm_financial_summary(farmer=self.farmer)
        csv_text = generate_financial_excel_csv(self.farmer, summary)
        self.assertIn("FARM BUSINESS FINANCIAL REPORT", csv_text)
        self.assertIn("FINANCIAL OVERVIEW", csv_text)
        self.assertIn("CROP-WISE PERFORMANCE", csv_text)
        self.assertIn("SALES TRANSACTIONS", csv_text)
        self.assertIn("EXPENSES RECORD", csv_text)
        self.assertIn("50000.00", csv_text)
        self.assertIn("35000.00", csv_text)
        self.assertIn("30000.00", csv_text)


class SalesViewsAndMultiTenantSecurityTests(TestCase):
    """Tests for multi-tenant protection, view rendering, and transactional workflows."""

    def setUp(self):
        self.farmer1 = Farmer.objects.create_user(
            username="f1_user", password="password123", phone_number="9876543211"
        )
        self.farmer2 = Farmer.objects.create_user(
            username="f2_user", password="password123", phone_number="9876543212"
        )
        self.buyer1 = Buyer.objects.create(farmer=self.farmer1, name="Buyer F1")
        self.buyer2 = Buyer.objects.create(farmer=self.farmer2, name="Buyer F2")
        self.crop = Crop.objects.create(
            name="Maize", category="cereal", average_duration_days=100, water_requirement_mm=500
        )
        self.sale1 = Sale.objects.create(
            farmer=self.farmer1,
            buyer=self.buyer1,
            crop=self.crop,
            quantity_kg=Decimal("100.00"),
            price_per_kg=Decimal("20.00"),
            sale_date=date.today(),
        )

    def test_farmer2_cannot_view_farmer1_sale(self):
        self.client.login(username="f2_user", password="password123")
        url = reverse("sales:sale_detail", kwargs={"pk": self.sale1.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_farmer2_cannot_delete_farmer1_sale(self):
        self.client.login(username="f2_user", password="password123")
        url = reverse("sales:sale_delete", kwargs={"pk": self.sale1.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Sale.objects.filter(pk=self.sale1.pk).exists())

    def test_farmer2_cannot_generate_farmer1_invoice(self):
        self.client.login(username="f2_user", password="password123")
        url = reverse("sales:invoice", kwargs={"sale_id": self.sale1.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_financial_summary_view_renders(self):
        self.client.login(username="f1_user", password="password123")
        url = reverse("sales:financial_summary")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Profit & Loss Statement")
        self.assertContains(response, "Maize")

    def test_report_pdf_download_view_streams_pdf(self):
        self.client.login(username="f1_user", password="password123")
        url = reverse("sales:report_pdf")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")

    def test_report_excel_download_view_streams_csv(self):
        self.client.login(username="f1_user", password="password123")
        url = reverse("sales:report_excel")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/csv")
