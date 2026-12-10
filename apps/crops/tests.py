from datetime import date, timedelta
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.test import TestCase, Client
from django.urls import reverse

from apps.farmers.models import Farmer, Farm
from apps.crops.models import (
    Crop, CropCycle, CropGrowthStage, CultivationTask,
    CropInputApplication, create_default_growth_stages
)


class CropLifecycleValidationTests(TestCase):
    """Verifies model-level and business logic validation on crop cycles."""

    def setUp(self):
        self.farmer = Farmer.objects.create_user(
            username="kisan1", password="password123"
        )
        self.farm = Farm.objects.create(
            farmer=self.farmer,
            name="Green Valley",
            area_in_acres=Decimal("10.00"),
            soil_type="loamy",
        )
        self.crop = Crop.objects.create(
            name="Tomato",
            category="vegetable",
            average_duration_days=90,
        )

    def test_area_planted_cannot_exceed_farm_area(self):
        """A farmer cannot plant more acres than the total area of the selected farm."""
        cycle = CropCycle(
            farmer=self.farmer,
            farm=self.farm,
            crop=self.crop,
            area_planted_acres=Decimal("15.00"),  # Exceeds 10.00
            planned_sowing_date=date.today(),
        )
        with self.assertRaises(ValidationError) as ctx:
            cycle.full_clean()
        self.assertIn("area_planted_acres", ctx.exception.message_dict)

    def test_expected_harvest_cannot_precede_planned_sowing(self):
        """Harvest date cannot be scheduled prior to sowing date."""
        today = date.today()
        cycle = CropCycle(
            farmer=self.farmer,
            farm=self.farm,
            crop=self.crop,
            area_planted_acres=Decimal("5.00"),
            planned_sowing_date=today,
            expected_harvest_date=today - timedelta(days=5),  # Invalid
        )
        with self.assertRaises(ValidationError) as ctx:
            cycle.full_clean()
        self.assertIn("expected_harvest_date", ctx.exception.message_dict)

    def test_actual_harvest_cannot_precede_actual_sowing(self):
        """Actual harvest date cannot occur before the crop was actually sown."""
        today = date.today()
        cycle = CropCycle(
            farmer=self.farmer,
            farm=self.farm,
            crop=self.crop,
            area_planted_acres=Decimal("5.00"),
            planned_sowing_date=today - timedelta(days=30),
            actual_sowing_date=today - timedelta(days=20),
            actual_harvest_date=today - timedelta(days=25),  # Before actual sowing
        )
        with self.assertRaises(ValidationError) as ctx:
            cycle.full_clean()
        self.assertIn("actual_harvest_date", ctx.exception.message_dict)

    def test_auto_calculation_of_expected_harvest_date(self):
        """When expected harvest date is omitted, it auto-computes using crop average duration."""
        today = date.today()
        cycle = CropCycle.objects.create(
            farmer=self.farmer,
            farm=self.farm,
            crop=self.crop,
            area_planted_acres=Decimal("4.00"),
            planned_sowing_date=today,
        )
        expected_date = today + timedelta(days=90)
        self.assertEqual(cycle.expected_harvest_date, expected_date)


class CropLifecycleManagementAndStagesTests(TestCase):
    """Verifies growth stages, cultivation tasks, and input applications."""

    def setUp(self):
        self.client = Client()
        self.farmer = Farmer.objects.create_user(
            username="ram", password="password123"
        )
        self.client.login(username="ram", password="password123")

        self.farm = Farm.objects.create(
            farmer=self.farmer,
            name="Sunrise Farm",
            area_in_acres=Decimal("20.00"),
            soil_type="black",
        )
        self.crop_wheat = Crop.objects.create(
            name="Wheat",
            category="cereal",
            average_duration_days=120,
        )
        self.cycle = CropCycle.objects.create(
            farmer=self.farmer,
            farm=self.farm,
            crop=self.crop_wheat,
            area_planted_acres=Decimal("8.00"),
            planned_sowing_date=date.today() - timedelta(days=15),
            status="growing",
        )

    def test_default_growth_stages_generation(self):
        """Helper creates structured growth stages for the cycle."""
        stages = create_default_growth_stages(self.cycle)
        self.assertEqual(len(stages), 5)
        self.assertEqual(self.cycle.growth_stages.count(), 5)

        # Toggle first stage completion
        first_stage = self.cycle.growth_stages.first()
        toggle_url = reverse("crops:stage_toggle", kwargs={"pk": first_stage.pk})
        response = self.client.post(toggle_url)
        self.assertEqual(response.status_code, 302)

        first_stage.refresh_from_db()
        self.assertIsNotNone(first_stage.is_completed)

    def test_cultivation_tasks_and_reminders(self):
        """Cultivation tasks track due dates, overdue statuses, and completion."""
        today = date.today()

        # Overdue task
        task_overdue = CultivationTask.objects.create(
            crop_cycle=self.cycle,
            title="First weeding",
            task_type="weeding",
            due_date=today - timedelta(days=3),
            priority="high",
        )
        self.assertTrue(task_overdue.is_overdue)

        # Toggle completion
        toggle_url = reverse("crops:task_toggle", kwargs={"pk": task_overdue.pk})
        self.client.post(toggle_url)
        task_overdue.refresh_from_db()
        self.assertTrue(task_overdue.is_completed)
        self.assertFalse(task_overdue.is_overdue)

    def test_fertilizer_and_pesticide_input_applications(self):
        """Inputs record chemical/organic applications and track costs."""
        input_app = CropInputApplication.objects.create(
            crop_cycle=self.cycle,
            application_type="fertilizer",
            product_name="DAP (Di-ammonium Phosphate)",
            dosage_per_acre="50 kg/acre",
            total_quantity=Decimal("400.00"),
            unit="kg",
            application_date=date.today(),
            cost=Decimal("11000.00"),
        )
        self.assertEqual(self.cycle.input_applications.count(), 1)
        self.assertEqual(self.cycle.input_applications.first().cost, Decimal("11000.00"))


class CropLifecycleFarmerIsolationTests(TestCase):
    """Verifies that farmers can never access, edit, or tamper with another farmer's crop data."""

    def setUp(self):
        self.client_a = Client()
        self.client_b = Client()

        self.farmer_a = Farmer.objects.create_user(username="farmer_a", password="password_a")
        self.farmer_b = Farmer.objects.create_user(username="farmer_b", password="password_b")

        self.client_a.login(username="farmer_a", password="password_a")
        self.client_b.login(username="farmer_b", password="password_b")

        self.crop = Crop.objects.create(name="Maize", category="cereal", average_duration_days=100)
        self.farm_a = Farm.objects.create(farmer=self.farmer_a, name="Farm A", area_in_acres=Decimal("10.00"))
        self.farm_b = Farm.objects.create(farmer=self.farmer_b, name="Farm B", area_in_acres=Decimal("10.00"))

        self.cycle_a = CropCycle.objects.create(
            farmer=self.farmer_a,
            farm=self.farm_a,
            crop=self.crop,
            area_planted_acres=Decimal("5.00"),
            planned_sowing_date=date.today(),
        )

    def test_farmer_b_cannot_view_farmer_a_cycle(self):
        """Farmer B requesting Farmer A's crop cycle detail gets HTTP 404."""
        url = reverse("crops:cycle_detail", kwargs={"pk": self.cycle_a.pk})
        response = self.client_b.get(url)
        self.assertEqual(response.status_code, 404)

    def test_farmer_b_cannot_edit_farmer_a_cycle(self):
        """Farmer B requesting Farmer A's edit page gets HTTP 404."""
        url = reverse("crops:cycle_edit", kwargs={"pk": self.cycle_a.pk})
        response = self.client_b.get(url)
        self.assertEqual(response.status_code, 404)

    def test_farmer_b_cannot_view_farmer_a_farm_rotation(self):
        """Farmer B cannot view Farmer A's farm rotation timeline."""
        url = reverse("crops:farm_rotation", kwargs={"farm_id": self.farm_a.pk})
        response = self.client_b.get(url)
        self.assertEqual(response.status_code, 404)


class CropRotationAndSearchFilterTests(TestCase):
    """Verifies multi-filter search and farm succession history."""

    def setUp(self):
        self.client = Client()
        self.farmer = Farmer.objects.create_user(username="suresh", password="password123")
        self.client.login(username="suresh", password="password123")

        self.farm = Farm.objects.create(farmer=self.farmer, name="Delta Field", area_in_acres=Decimal("30.00"))
        self.crop_rice = Crop.objects.create(name="Rice (Paddy)", category="cereal", average_duration_days=120)
        self.crop_pulse = Crop.objects.create(name="Black Gram", category="pulse", average_duration_days=70)

        today = date.today()
        # Rotation 1: Cereal
        CropCycle.objects.create(
            farmer=self.farmer, farm=self.farm, crop=self.crop_rice,
            area_planted_acres=Decimal("10.00"),
            planned_sowing_date=today - timedelta(days=150),
            actual_harvest_date=today - timedelta(days=30),
            status="harvested",
        )
        # Rotation 2: Pulse (nitrogen fixing)
        CropCycle.objects.create(
            farmer=self.farmer, farm=self.farm, crop=self.crop_pulse,
            area_planted_acres=Decimal("10.00"),
            planned_sowing_date=today - timedelta(days=20),
            status="growing",
        )

    def test_search_and_filters_in_cycle_list(self):
        """Search query 'Black Gram' filters correctly."""
        url = reverse("crops:cycle_list") + "?q=Gram"
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["cycles"]), 1)
        self.assertEqual(response.context["cycles"][0].crop.name, "Black Gram")

    def test_farm_rotation_analysis_detects_legume(self):
        """Farm rotation view identifies pulse/legume in succession history."""
        url = reverse("crops:farm_rotation", kwargs={"farm_id": self.farm.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

        insights = response.context["insights"]
        # Must detect pulse crop
        self.assertTrue(any("Legume/Pulse" in i for i in insights))
        self.assertEqual(response.context["unique_crops_count"], 2)
