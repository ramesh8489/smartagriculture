from datetime import date, timedelta
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse

from apps.farmers.models import Farmer, Farm
from apps.crops.models import Crop, CropCycle
from apps.sales.models import Buyer, Sale
from apps.analytics.models import Expense
from apps.irrigation.models import IrrigationSchedule
from apps.weather.models import WeatherAlert
from apps.disease.models import Disease, DiseaseScan
from apps.dashboard.views import (
    get_monthly_finance_series,
    get_crop_distribution_data,
    get_pending_tasks,
    get_recent_activities,
)


class DashboardAccessPermissionTests(TestCase):
    """Verifies that access controls and role-based permissions are strictly enforced."""

    def setUp(self):
        self.client = Client()
        self.farmer = Farmer.objects.create_user(
            username="testfarmer",
            password="testpassword123",
            is_farmer=True,
            is_staff=False,
        )
        self.staff_user = Farmer.objects.create_user(
            username="adminuser",
            password="adminpassword123",
            is_farmer=False,
            is_staff=True,
        )

    def test_anonymous_user_redirected_to_login(self):
        """Unauthenticated requests to the farmer dashboard must redirect to login."""
        response = self.client.get(reverse("dashboard:home"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("farmers:login"), response.url)

    def test_authenticated_farmer_can_access_dashboard(self):
        """Logged-in farmers can access their personal dashboard."""
        self.client.login(username="testfarmer", password="testpassword123")
        response = self.client.get(reverse("dashboard:home"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "dashboard/home.html")

    def test_non_staff_farmer_forbidden_from_admin_dashboard(self):
        """Regular farmers cannot access the staff/admin dashboard (HTTP 403)."""
        self.client.login(username="testfarmer", password="testpassword123")
        response = self.client.get(reverse("dashboard:admin_home"))
        self.assertEqual(response.status_code, 403)

    def test_staff_user_can_access_admin_dashboard(self):
        """Staff members can view the platform-wide admin dashboard."""
        self.client.login(username="adminuser", password="adminpassword123")
        response = self.client.get(reverse("dashboard:admin_home"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "dashboard/admin_home.html")

    def test_integrations_status_page_restricted_to_staff(self):
        self.client.login(username="testfarmer", password="testpassword123")
        self.assertEqual(self.client.get(reverse("dashboard:integrations")).status_code, 403)

        self.client.login(username="adminuser", password="adminpassword123")
        resp = self.client.get(reverse("dashboard:integrations"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "OpenWeatherMap")


class DashboardMetricsAndCalculationsTests(TestCase):
    """Verifies all calculations, financial aggregates, pending tasks, and Chart.js series."""

    def setUp(self):
        self.client = Client()
        self.farmer = Farmer.objects.create_user(
            username="rajesh",
            password="password123",
            first_name="Rajesh",
            last_name="Kumar",
        )
        self.client.login(username="rajesh", password="password123")

        # Create Farms
        self.farm1 = Farm.objects.create(
            farmer=self.farmer,
            name="North Green Farm",
            area_in_acres=Decimal("12.50"),
            soil_type="loamy",
        )
        self.farm2 = Farm.objects.create(
            farmer=self.farmer,
            name="South River Farm",
            area_in_acres=Decimal("7.50"),
            soil_type="black",
        )

        # Create Crops & Cycles
        self.crop_tomato = Crop.objects.create(
            name="Tomato", category="vegetable", average_duration_days=90
        )
        self.crop_wheat = Crop.objects.create(
            name="Wheat", category="cereal", average_duration_days=120
        )

        today = date.today()

        # Active cycle
        self.active_cycle = CropCycle.objects.create(
            farmer=self.farmer,
            farm=self.farm1,
            crop=self.crop_tomato,
            area_planted_acres=Decimal("5.00"),
            planned_sowing_date=today - timedelta(days=20),
            actual_sowing_date=today - timedelta(days=20),
            expected_harvest_date=today + timedelta(days=10),
            status="growing",
        )

        # Harvested cycle with yield
        self.harvested_cycle = CropCycle.objects.create(
            farmer=self.farmer,
            farm=self.farm2,
            crop=self.crop_wheat,
            area_planted_acres=Decimal("6.00"),
            planned_sowing_date=today - timedelta(days=130),
            actual_sowing_date=today - timedelta(days=130),
            actual_harvest_date=today - timedelta(days=10),
            status="harvested",
            yield_quantity_kg=Decimal("1250.00"),
        )

        # Buyer & Sales
        self.buyer = Buyer.objects.create(name="Agro Corp", phone_number="9876543210")
        self.sale1 = Sale.objects.create(
            farmer=self.farmer,
            buyer=self.buyer,
            crop=self.crop_wheat,
            crop_cycle=self.harvested_cycle,
            quantity_kg=Decimal("1000.00"),
            price_per_kg=Decimal("25.00"),
            sale_date=today,
            payment_status="paid",
            amount_paid=Decimal("25000.00"),
        )
        self.sale2 = Sale.objects.create(
            farmer=self.farmer,
            buyer=self.buyer,
            crop=self.crop_tomato,
            crop_cycle=self.active_cycle,
            quantity_kg=Decimal("200.00"),
            price_per_kg=Decimal("40.00"),
            sale_date=today,
            payment_status="partial",
            amount_paid=Decimal("5000.00"),  # balance due 3000
        )

        # Expenses
        self.exp1 = Expense.objects.create(
            crop_cycle=self.active_cycle,
            category="seeds",
            amount=Decimal("3500.00"),
            date=today,
        )
        self.exp2 = Expense.objects.create(
            crop_cycle=self.active_cycle,
            category="fertilizer",
            amount=Decimal("4500.00"),
            date=today,
        )

        # Irrigation Schedule
        self.irr_schedule = IrrigationSchedule.objects.create(
            crop_cycle=self.active_cycle,
            method="drip",
            frequency_days=4,
            water_required_liters_per_acre=Decimal("2000.00"),
            next_scheduled_date=today + timedelta(days=2),
            is_active=True,
        )

        # Weather Alert
        self.alert = WeatherAlert.objects.create(
            farm=self.farm1,
            title="Heavy Rain Warning",
            description="Expected 60mm rainfall.",
            severity="high",
            is_read=False,
        )

    def test_dashboard_context_metrics(self):
        """Verifies that all aggregated counts, acreage, and financial totals are correct."""
        response = self.client.get(reverse("dashboard:home"))
        self.assertEqual(response.status_code, 200)

        ctx = response.context
        self.assertEqual(ctx["farm_count"], 2)
        self.assertEqual(ctx["total_land_acres"], Decimal("20.00"))
        self.assertEqual(ctx["planted_acres"], Decimal("5.00"))
        self.assertEqual(ctx["active_cycle_count"], 1)
        self.assertEqual(ctx["harvested_yield"], Decimal("1250.00"))

        # Sales: 1000*25 (25000) + 200*40 (8000) = 33,000
        self.assertEqual(ctx["total_revenue"], Decimal("33000.00"))
        # Expenses: 3500 + 4500 = 8,000
        self.assertEqual(ctx["total_expenses"], Decimal("8000.00"))
        # Net profit: 33000 - 8000 = 25,000
        self.assertEqual(ctx["net_profit"], Decimal("25000.00"))

        self.assertEqual(len(ctx["weather_alerts"]), 1)

    def test_monthly_finance_series_calculation(self):
        """Verifies that the Chart.js monthly series accurately groups data for the past 6 months."""
        series = get_monthly_finance_series(farmer=self.farmer, num_months=6)
        self.assertEqual(len(series["labels"]), 6)
        self.assertEqual(len(series["sales"]), 6)
        self.assertEqual(len(series["expenses"]), 6)
        self.assertEqual(len(series["net"]), 6)
        self.assertTrue(series["has_data"])

        # Current month must reflect the created sales and expenses
        current_month_sales = series["sales"][-1]
        current_month_expenses = series["expenses"][-1]
        self.assertEqual(current_month_sales, 33000.0)
        self.assertEqual(current_month_expenses, 8000.0)
        self.assertEqual(series["net"][-1], 25000.0)

    def test_crop_distribution_calculation(self):
        """Verifies that crop acreage breakdown matches planted cycles."""
        dist = get_crop_distribution_data(farmer=self.farmer)
        self.assertTrue(dist["has_data"])
        self.assertIn("Wheat", dist["labels"])
        self.assertIn("Tomato", dist["labels"])

    def test_pending_tasks_generation(self):
        """Verifies that upcoming irrigation, harvests, and partial sales are tagged as pending tasks."""
        tasks = get_pending_tasks(self.farmer)
        task_categories = [t["category"] for t in tasks]

        self.assertIn("Irrigation", task_categories)
        self.assertIn("Harvest", task_categories)
        self.assertIn("Payment", task_categories)

        # Check partial sale badge
        payment_tasks = [t for t in tasks if t["category"] == "Payment"]
        self.assertEqual(len(payment_tasks), 1)
        self.assertEqual(payment_tasks[0]["badge"], "Partial")


class DashboardEmptyDatasetTests(TestCase):
    """Verifies that a brand-new farmer with zero records loads cleanly without errors."""

    def setUp(self):
        self.client = Client()
        self.empty_farmer = Farmer.objects.create_user(
            username="newfarmer",
            password="securepassword123",
        )
        self.client.login(username="newfarmer", password="securepassword123")

    def test_empty_dataset_renders_without_crash(self):
        """Dashboard must handle 0 farms, 0 crops, 0 sales, and 0 expenses gracefully."""
        response = self.client.get(reverse("dashboard:home"))
        self.assertEqual(response.status_code, 200)

        ctx = response.context
        self.assertEqual(ctx["farm_count"], 0)
        self.assertEqual(ctx["total_land_acres"], 0)
        self.assertEqual(ctx["planted_acres"], 0)
        self.assertEqual(ctx["total_revenue"], 0)
        self.assertEqual(ctx["total_expenses"], 0)
        self.assertEqual(ctx["net_profit"], 0)
        self.assertEqual(len(ctx["pending_tasks"]), 0)
        self.assertEqual(len(ctx["recent_activities"]), 0)

        # Verify Chart.js has_data flags are False
        self.assertFalse(ctx["finance_chart"]["has_data"])
        self.assertFalse(ctx["crop_chart"]["has_data"])
