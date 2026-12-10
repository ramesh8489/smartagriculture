from datetime import date, timedelta
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.test import TestCase, Client
from django.urls import reverse

from apps.farmers.models import Farmer, Farm
from apps.crops.models import Crop, CropCycle
from apps.analytics.models import Expense
from apps.alerts.models import Notification
from .models import Supplier, InventoryItem, StockTransaction
from .services import (
    record_stock_transaction,
    get_inventory_dashboard_metrics,
    generate_inventory_csv_export,
)


class InventoryModelAndCalculationTests(TestCase):
    def setUp(self):
        self.farmer = Farmer.objects.create_user(
            username="kisan1",
            password="testpassword123",
            phone_number="9876543210",
        )
        self.crop = Crop.objects.create(
            name="Wheat HD-2967",
            category="cereal",
            average_duration_days=120,
        )
        self.supplier = Supplier.objects.create(
            farmer=self.farmer,
            name="Bharat Krishi Kendra",
            category="fertilizers",
            phone="9876501234",
            license_number="LIC-2026-F01",
        )
        self.item = InventoryItem.objects.create(
            farmer=self.farmer,
            name="DAP Fertilizer",
            category="fertilizer",
            crop=self.crop,
            unit="bag",
            minimum_threshold=Decimal("10.00"),
            reorder_quantity=Decimal("25.00"),
            preferred_supplier=self.supplier,
            unit_cost_estimate=Decimal("1350.00"),
        )

    def test_stock_initially_zero(self):
        """Item has 0 stock before any movements are recorded."""
        self.assertEqual(self.item.calculate_stock(), Decimal("0.00"))
        self.assertEqual(self.item.current_stock, Decimal("0.00"))
        self.assertTrue(self.item.is_out_of_stock)

    def test_stock_calculated_from_validated_transactions(self):
        """Stock is derived from transaction ledger, not arbitrary numbers."""
        # 1. Purchase 50 bags
        record_stock_transaction(
            farmer=self.farmer,
            item=self.item,
            transaction_type="purchase",
            quantity=Decimal("50.00"),
            unit_price=Decimal("1350.00"),
            date_val=date.today(),
            supplier=self.supplier,
        )
        self.assertEqual(self.item.calculate_stock(), Decimal("50.00"))
        self.assertFalse(self.item.is_out_of_stock)
        self.assertFalse(self.item.is_low_stock)

        # 2. Issue 15 bags to field
        record_stock_transaction(
            farmer=self.farmer,
            item=self.item,
            transaction_type="issue",
            quantity=Decimal("15.00"),
            date_val=date.today(),
            purpose="Basal dressing",
        )
        self.assertEqual(self.item.calculate_stock(), Decimal("35.00"))

        # 3. Issue another 30 bags (leaves 5 bags, which is <= minimum_threshold 10)
        record_stock_transaction(
            farmer=self.farmer,
            item=self.item,
            transaction_type="issue",
            quantity=Decimal("30.00"),
            date_val=date.today(),
        )
        self.assertEqual(self.item.calculate_stock(), Decimal("5.00"))
        self.assertTrue(self.item.is_low_stock)
        self.assertEqual(self.item.stock_status, "low_stock")

    def test_negative_stock_prevented_on_issue(self):
        """Attempting to issue more than available stock is rejected."""
        # Add 10 bags
        record_stock_transaction(
            farmer=self.farmer,
            item=self.item,
            transaction_type="purchase",
            quantity=Decimal("10.00"),
            unit_price=Decimal("1350.00"),
        )
        self.assertEqual(self.item.calculate_stock(), Decimal("10.00"))

        # Attempt to issue 15 bags
        with self.assertRaises(ValidationError):
            record_stock_transaction(
                farmer=self.farmer,
                item=self.item,
                transaction_type="issue",
                quantity=Decimal("15.00"),
            )

        # Stock remains strictly 10.00
        self.assertEqual(self.item.calculate_stock(), Decimal("10.00"))

    def test_model_clean_validation_rules(self):
        """Quantity must be > 0 and date cannot be future."""
        # Negative threshold rejected
        invalid_item = InventoryItem(
            farmer=self.farmer,
            name="Bad Item",
            category="seeds",
            unit="kg",
            minimum_threshold=Decimal("-5.00"),
        )
        with self.assertRaises(ValidationError):
            invalid_item.full_clean()

        # Zero or negative quantity rejected in transaction
        invalid_tx = StockTransaction(
            farmer=self.farmer,
            item=self.item,
            transaction_type="purchase",
            quantity=Decimal("0.00"),
            unit_price=Decimal("100.00"),
            date=date.today(),
        )
        with self.assertRaises(ValidationError):
            invalid_tx.full_clean()

        # Future date rejected
        future_tx = StockTransaction(
            farmer=self.farmer,
            item=self.item,
            transaction_type="purchase",
            quantity=Decimal("10.00"),
            date=date.today() + timedelta(days=2),
        )
        with self.assertRaises(ValidationError):
            future_tx.full_clean()


class InventoryExpenseAndCropIntegrationTests(TestCase):
    def setUp(self):
        self.farmer = Farmer.objects.create_user(
            username="kisan2",
            password="testpassword123",
        )
        self.farm = Farm.objects.create(
            farmer=self.farmer,
            name="Green Acres",
            area_in_acres=Decimal("20.00"),
        )
        self.crop = Crop.objects.create(
            name="Mustard Pusa Bold",
            category="cash_crop",
            average_duration_days=110,
        )
        self.cycle = CropCycle.objects.create(
            farmer=self.farmer,
            farm=self.farm,
            crop=self.crop,
            area_planted_acres=Decimal("5.00"),
            planned_sowing_date=date.today(),
            status="growing",
        )
        self.seed_item = InventoryItem.objects.create(
            farmer=self.farmer,
            name="Mustard Seed Certified",
            category="seeds",
            crop=self.crop,
            unit="kg",
            minimum_threshold=Decimal("5.00"),
            unit_cost_estimate=Decimal("180.00"),
        )

    def test_purchase_auto_records_expense(self):
        """Recording inward purchase automatically synchronizes with Analytics Expense module."""
        initial_expenses = Expense.objects.filter(farmer=self.farmer).count()

        tx = record_stock_transaction(
            farmer=self.farmer,
            item=self.seed_item,
            transaction_type="purchase",
            quantity=Decimal("20.00"),
            unit_price=Decimal("180.00"),
            date_val=date.today(),
            invoice_number="INV-SEED-901",
            auto_record_expense=True,
        )

        self.assertIsNotNone(tx.expense)
        self.assertEqual(Expense.objects.filter(farmer=self.farmer).count(), initial_expenses + 1)
        exp = tx.expense
        self.assertEqual(exp.amount, Decimal("3600.00"))  # 20 * 180
        self.assertEqual(exp.category, "seeds")
        self.assertIn("Auto-recorded from Inventory Purchase", exp.notes)

    def test_stock_issue_linked_to_crop_cycle(self):
        """Stock issue tracks consumption directly against CropCycle."""
        # First purchase stock
        record_stock_transaction(
            farmer=self.farmer,
            item=self.seed_item,
            transaction_type="purchase",
            quantity=Decimal("20.00"),
            unit_price=Decimal("180.00"),
        )

        # Issue 12kg for sowing
        issue_tx = record_stock_transaction(
            farmer=self.farmer,
            item=self.seed_item,
            transaction_type="issue",
            quantity=Decimal("12.00"),
            crop_cycle=self.cycle,
            purpose="Sowing Plot 1",
        )

        self.assertEqual(issue_tx.crop_cycle, self.cycle)
        self.assertEqual(issue_tx.farm, self.farm)
        self.assertEqual(issue_tx.crop, self.crop)
        self.assertEqual(self.seed_item.calculate_stock(), Decimal("8.00"))

    def test_low_stock_and_expiry_alerts_generated(self):
        """Low stock and expiry notifications are automatically dispatched."""
        # Purchase with expiry within 10 days
        soon_expiry = date.today() + timedelta(days=10)
        record_stock_transaction(
            farmer=self.farmer,
            item=self.seed_item,
            transaction_type="purchase",
            quantity=Decimal("10.00"),
            expiry_date=soon_expiry,
        )

        notifs = Notification.objects.filter(farmer=self.farmer)
        self.assertTrue(notifs.filter(title__icontains="Near Expiry").exists())

        # Issue 7kg, leaving 3kg (<= min threshold 5kg)
        record_stock_transaction(
            farmer=self.farmer,
            item=self.seed_item,
            transaction_type="issue",
            quantity=Decimal("7.00"),
        )

        low_notifs = Notification.objects.filter(farmer=self.farmer, title__icontains="Stock Alert")
        self.assertTrue(low_notifs.exists())


class InventoryPermissionsAndMultiTenantTests(TestCase):
    def setUp(self):
        self.farmer_a = Farmer.objects.create_user(username="farmer_a", password="passwordA")
        self.farmer_b = Farmer.objects.create_user(username="farmer_b", password="passwordB")

        self.item_a = InventoryItem.objects.create(
            farmer=self.farmer_a,
            name="Urea Fertilizer",
            category="fertilizer",
            unit="bag",
            minimum_threshold=Decimal("5.00"),
            unit_cost_estimate=Decimal("270.00"),
        )
        record_stock_transaction(
            farmer=self.farmer_a,
            item=self.item_a,
            transaction_type="purchase",
            quantity=Decimal("20.00"),
            unit_price=Decimal("270.00"),
        )

        self.client_a = Client()
        self.client_a.login(username="farmer_a", password="passwordA")

        self.client_b = Client()
        self.client_b.login(username="farmer_b", password="passwordB")

    def test_farmer_b_cannot_view_farmer_a_item(self):
        """Farmer B gets 404 when attempting to access Farmer A's inventory item."""
        url = reverse("inventory:item_detail", kwargs={"pk": self.item_a.pk})
        response = self.client_b.get(url)
        self.assertEqual(response.status_code, 404)

    def test_farmer_b_cannot_issue_farmer_a_item(self):
        """Farmer B cannot issue stock from Farmer A's inventory."""
        with self.assertRaises(Exception):
            record_stock_transaction(
                farmer=self.farmer_b,
                item=self.item_a,
                transaction_type="issue",
                quantity=Decimal("5.00"),
            )

    def test_delete_protection_when_transactions_exist(self):
        """Item cannot be deleted if transactions are logged."""
        delete_url = reverse("inventory:item_delete", kwargs={"pk": self.item_a.pk})
        response = self.client_a.post(delete_url)
        # Should redirect back to detail with error message, NOT delete
        self.assertTrue(InventoryItem.objects.filter(pk=self.item_a.pk).exists())


class InventoryViewsAndExportTests(TestCase):
    def setUp(self):
        self.farmer = Farmer.objects.create_user(username="farmer_views", password="password123")
        self.client = Client()
        self.client.login(username="farmer_views", password="password123")

        self.supplier = Supplier.objects.create(
            farmer=self.farmer,
            name="Apex Agro Chemicals",
            category="pesticides",
            phone="9876543210",
        )
        self.item = InventoryItem.objects.create(
            farmer=self.farmer,
            name="Neem Oil Organic Spray",
            category="pesticide",
            unit="liter",
            minimum_threshold=Decimal("10.00"),
            unit_cost_estimate=Decimal("450.00"),
            preferred_supplier=self.supplier,
        )

    def test_item_list_view(self):
        response = self.client.get(reverse("inventory:item_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Neem Oil Organic Spray")
        self.assertIn("metrics", response.context)

    def test_item_create_view(self):
        response = self.client.post(reverse("inventory:item_create"), {
            "name": "NPK 19:19:19",
            "category": "fertilizer",
            "unit": "kg",
            "minimum_threshold": "15.00",
            "reorder_quantity": "50.00",
            "unit_cost_estimate": "120.00",
            "preferred_supplier": self.supplier.pk,
            "sku": "NPK-191919",
            "storage_location": "Shed A",
            "description": "Water soluble fertilizer",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(InventoryItem.objects.filter(name="NPK 19:19:19", farmer=self.farmer).exists())

    def test_stock_purchase_view(self):
        response = self.client.post(reverse("inventory:purchase_create"), {
            "item": self.item.pk,
            "supplier": self.supplier.pk,
            "quantity": "25.00",
            "unit_price": "450.00",
            "date": date.today().isoformat(),
            "invoice_number": "INV-NEEM-001",
            "batch_number": "BATCH-01",
            "auto_record_expense": "on",
            "purpose": "Pest defense procurement",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.item.calculate_stock(), Decimal("25.00"))

    def test_stock_issue_view_success_and_overdraft_prevention(self):
        # 1. Purchase 10 liters
        record_stock_transaction(
            farmer=self.farmer,
            item=self.item,
            transaction_type="purchase",
            quantity=Decimal("10.00"),
            unit_price=Decimal("450.00"),
        )

        # 2. Issue 4 liters -> success
        response = self.client.post(reverse("inventory:issue_create"), {
            "item": self.item.pk,
            "quantity": "4.00",
            "date": date.today().isoformat(),
            "purpose": "Plot 1 prophylactic spray",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.item.calculate_stock(), Decimal("6.00"))

        # 3. Attempt to issue 10 liters when only 6 available -> form validation error
        response_fail = self.client.post(reverse("inventory:issue_create"), {
            "item": self.item.pk,
            "quantity": "10.00",
            "date": date.today().isoformat(),
            "purpose": "Plot 2",
        })
        self.assertEqual(response_fail.status_code, 200)
        self.assertFormError(
            response_fail.context["form"], "quantity",
            "Cannot issue 10.00 liter. Only 6 liter available in stock. Overdrafts and negative stock are strictly prevented."
        )

    def test_csv_export_view(self):
        response = self.client.get(reverse("inventory:export_csv"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/csv")
        content = response.content.decode("utf-8")
        self.assertIn("Item Name,Category,SKU / Code,Current Stock", content)
        self.assertIn("Neem Oil Organic Spray", content)

    def test_supplier_views(self):
        # List
        resp = self.client.get(reverse("inventory:supplier_list"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Apex Agro Chemicals")

        # Detail
        resp_detail = self.client.get(reverse("inventory:supplier_detail", kwargs={"pk": self.supplier.pk}))
        self.assertEqual(resp_detail.status_code, 200)
        self.assertContains(resp_detail, "Apex Agro Chemicals")
