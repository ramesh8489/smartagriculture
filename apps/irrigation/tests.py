from datetime import date, timedelta
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse

from apps.farmers.models import Farmer, Farm
from apps.crops.models import Crop, CropCycle
from apps.weather.models import WeatherForecast
from apps.irrigation.models import IrrigationSchedule, IrrigationLog


class IrrigationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.farmer1 = Farmer.objects.create_user(
            username="farmer1", password="password123", email="farmer1@example.com"
        )
        self.farmer2 = Farmer.objects.create_user(
            username="farmer2", password="password123", email="farmer2@example.com"
        )

        self.farm1 = Farm.objects.create(
            farmer=self.farmer1,
            name="Green Valley Farm",
            area_in_acres=Decimal("12.50"),
            latitude=Decimal("13.0827"),
            longitude=Decimal("80.2707"),
        )
        self.farm2 = Farm.objects.create(
            farmer=self.farmer2,
            name="Sunrise Acres",
            area_in_acres=Decimal("8.00"),
        )

        self.crop_wheat = Crop.objects.create(
            name="Wheat HD-2967",
            category="cereal",
            average_duration_days=120,
            water_requirement_mm=450,
        )

        self.cycle1 = CropCycle.objects.create(
            farmer=self.farmer1,
            farm=self.farm1,
            crop=self.crop_wheat,
            area_planted_acres=Decimal("5.00"),
            planned_sowing_date=date.today() - timedelta(days=20),
            expected_harvest_date=date.today() + timedelta(days=70),
            status="growing",
        )
        self.cycle2 = CropCycle.objects.create(
            farmer=self.farmer2,
            farm=self.farm2,
            crop=self.crop_wheat,
            area_planted_acres=Decimal("4.00"),
            planned_sowing_date=date.today() - timedelta(days=15),
            expected_harvest_date=date.today() + timedelta(days=75),
            status="growing",
        )

        # Farmer 1 schedule
        self.schedule1 = IrrigationSchedule.objects.create(
            crop_cycle=self.cycle1,
            method="drip",
            frequency_days=5,
            water_required_liters_per_acre=Decimal("2000.00"),
            next_scheduled_date=date.today() + timedelta(days=2),
            is_active=True,
        )

        # Farmer 2 schedule
        self.schedule2 = IrrigationSchedule.objects.create(
            crop_cycle=self.cycle2,
            method="sprinkler",
            frequency_days=7,
            water_required_liters_per_acre=Decimal("3500.00"),
            next_scheduled_date=date.today() + timedelta(days=4),
            is_active=True,
        )

    def test_schedule_list_requires_login(self):
        """Unauthenticated user is redirected to login."""
        response = self.client.get(reverse("irrigation:schedule_list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response.url)

    def test_schedule_list_isolation_and_enrichment(self):
        """Farmer1 sees only their own schedules enriched with weather advisory and badges."""
        self.client.login(username="farmer1", password="password123")
        response = self.client.get(reverse("irrigation:schedule_list"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "irrigation/schedule_list.html")
        enriched = response.context["enriched_schedules"]
        self.assertEqual(len(enriched), 1)
        self.assertEqual(enriched[0]["schedule"].pk, self.schedule1.pk)
        self.assertEqual(enriched[0]["due_badge"], "Due in 2d")
        self.assertEqual(enriched[0]["due_class"], "info")
        self.assertIn("advisory", enriched[0])

    def test_schedule_weather_advisory_integration(self):
        """When rain is forecast for the farm, schedule list advisory recommends pause."""
        WeatherForecast.objects.create(
            farm=self.farm1,
            forecast_date=date.today() + timedelta(days=1),
            temp_min_celsius=Decimal("22.00"),
            temp_max_celsius=Decimal("28.00"),
            rainfall_expected_mm=Decimal("25.00"),
            condition="Rain",
        )

        self.client.login(username="farmer1", password="password123")
        response = self.client.get(reverse("irrigation:schedule_list"))
        enriched = response.context["enriched_schedules"]
        adv = enriched[0]["advisory"]
        self.assertEqual(adv["action"], "skip")
        self.assertIn("Pause / Delay", adv["title"])

    def test_create_schedule(self):
        """Farmer can create a new irrigation schedule for their crop cycle."""
        self.client.login(username="farmer1", password="password123")
        payload = {
            "crop_cycle": self.cycle1.pk,
            "method": "flood",
            "frequency_days": 10,
            "water_required_liters_per_acre": "4000.00",
            "next_scheduled_date": (date.today() + timedelta(days=5)).isoformat(),
            "is_active": True,
        }
        response = self.client.post(reverse("irrigation:schedule_add"), payload)
        self.assertRedirects(response, reverse("irrigation:schedule_list"))
        self.assertTrue(IrrigationSchedule.objects.filter(method="flood", frequency_days=10).exists())

    def test_log_irrigation_event_and_advance_schedule(self):
        """Logging an irrigation event records water volume and automatically advances next_scheduled_date."""
        self.client.login(username="farmer1", password="password123")
        initial_next_date = self.schedule1.next_scheduled_date
        log_date = date.today()

        payload = {
            "irrigated_on": log_date.isoformat(),
            "water_used_liters": "10000.00",
            "duration_minutes": 60,
            "notes": "Morning drip cycle completed",
        }
        url = reverse("irrigation:log_add", kwargs={"schedule_id": self.schedule1.pk})
        response = self.client.post(url, payload)
        self.assertRedirects(response, reverse("irrigation:schedule_list"))

        # Verify log creation
        log = IrrigationLog.objects.filter(schedule=self.schedule1).first()
        self.assertIsNotNone(log)
        self.assertEqual(log.water_used_liters, Decimal("10000.00"))
        self.assertEqual(log.duration_minutes, 60)

        # Verify schedule's next_scheduled_date advanced by frequency_days (5 days)
        self.schedule1.refresh_from_db()
        expected_next = log_date + timedelta(days=5)
        self.assertEqual(self.schedule1.next_scheduled_date, expected_next)
        self.assertNotEqual(self.schedule1.next_scheduled_date, initial_next_date)

    def test_cannot_log_irrigation_on_other_farmers_schedule(self):
        """Farmer2 cannot log an irrigation event on Farmer1's schedule (returns 404)."""
        self.client.login(username="farmer2", password="password123")
        payload = {
            "irrigated_on": date.today().isoformat(),
            "water_used_liters": "5000.00",
        }
        url = reverse("irrigation:log_add", kwargs={"schedule_id": self.schedule1.pk})
        response = self.client.post(url, payload)
        self.assertEqual(response.status_code, 404)

    def test_history_list_view_and_metrics(self):
        """History view displays water usage logs and KPI aggregates correctly."""
        # Create 2 logs for Farmer1
        IrrigationLog.objects.create(
            schedule=self.schedule1,
            irrigated_on=date.today() - timedelta(days=3),
            water_used_liters=Decimal("6000.00"),
            duration_minutes=45,
        )
        IrrigationLog.objects.create(
            schedule=self.schedule1,
            irrigated_on=date.today(),
            water_used_liters=Decimal("4000.00"),
            duration_minutes=30,
        )

        self.client.login(username="farmer1", password="password123")
        response = self.client.get(reverse("irrigation:history"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "irrigation/history.html")

        self.assertEqual(response.context["total_sessions"], 2)
        self.assertEqual(response.context["total_water_liters"], Decimal("10000.00"))
        self.assertEqual(response.context["avg_water_liters"], Decimal("5000.00"))

    def test_cannot_edit_or_delete_other_farmers_schedule(self):
        """Farmer2 cannot edit or delete Farmer1's schedule."""
        self.client.login(username="farmer2", password="password123")
        edit_url = reverse("irrigation:schedule_edit", kwargs={"pk": self.schedule1.pk})
        delete_url = reverse("irrigation:schedule_delete", kwargs={"pk": self.schedule1.pk})

        self.assertEqual(self.client.get(edit_url).status_code, 404)
        self.assertEqual(self.client.post(delete_url).status_code, 404)
