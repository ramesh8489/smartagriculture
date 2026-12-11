from datetime import date
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse

from apps.farmers.models import Farmer, Farm
from .models import FarmWorker, LaborLog, Equipment, EquipmentUsageLog


class OperationsTrackerTests(TestCase):
    def setUp(self):
        self.farmer = Farmer.objects.create_user(username="ops_farmer", password="password123")
        self.other = Farmer.objects.create_user(username="ops_other", password="password123")
        self.farm = Farm.objects.create(farmer=self.farmer, name="East Plot", area_in_acres=Decimal("5.00"))
        self.client = Client()
        self.client.login(username="ops_farmer", password="password123")
        self.client_other = Client()
        self.client_other.login(username="ops_other", password="password123")

    def test_worker_labor_and_equipment_workflow(self):
        self.client.post(
            reverse("operations:worker_add"),
            {"name": "Murugan", "phone": "9876543210", "skill_type": "harvest", "daily_wage": "600.00", "is_active": True},
        )
        worker = FarmWorker.objects.get(farmer=self.farmer)
        self.client.post(
            reverse("operations:labor_add"),
            {"worker": worker.pk, "farm": self.farm.pk, "work_date": date.today().isoformat(), "task_description": "Weeding", "attendance": "full_day", "wage_paid": "600.00"},
        )
        self.client.post(
            reverse("operations:equipment_add"),
            {"name": "Mahindra 575 Tractor", "category": "tractor", "ownership": "rented", "hourly_rate": "900.00", "vendor_name": "Agri CHC"},
        )
        equip = Equipment.objects.get(farmer=self.farmer)
        self.client.post(
            reverse("operations:usage_add"),
            {"equipment": equip.pk, "farm": self.farm.pk, "used_date": date.today().isoformat(), "hours_used": "3.00", "fuel_cost": "450.00", "rental_cost": "2700.00", "notes": "Ploughing"},
        )

        resp = self.client.get(reverse("operations:hub"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Murugan")
        self.assertContains(resp, "Mahindra 575 Tractor")
        self.assertEqual(resp.context["total_wages"], Decimal("600.00"))
        self.assertEqual(resp.context["total_machinery_cost"], Decimal("3150.00"))

        # Other farmer does not see private worker/equipment logs
        other_resp = self.client_other.get(reverse("operations:hub"))
        self.assertNotContains(other_resp, "Murugan")
