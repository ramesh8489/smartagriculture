from datetime import date, timedelta
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse

from apps.farmers.models import Farmer, Farm
from .models import LivestockGroup, DailyYieldLog, VaccinationSchedule


class LivestockTrackerTests(TestCase):
    def setUp(self):
        self.farmer = Farmer.objects.create_user(username="dairy_farmer", password="password123")
        self.other = Farmer.objects.create_user(username="other_farmer", password="password123")
        self.farm = Farm.objects.create(farmer=self.farmer, name="Dairy Shed Plot", area_in_acres=Decimal("2.00"))
        self.c = Client()
        self.c.login(username="dairy_farmer", password="password123")
        self.c_other = Client()
        self.c_other.login(username="other_farmer", password="password123")

    def test_livestock_group_yield_and_vaccination_workflow(self):
        self.c.post(
            reverse("livestock:group_add"),
            {
                "farm": self.farm.pk,
                "name": "Kangeyam Dairy Unit",
                "animal_type": "dairy_cow",
                "breed": "Kangeyam",
                "count": 4,
                "health_status": "healthy",
            },
        )
        group = LivestockGroup.objects.get(farmer=self.farmer)
        self.assertEqual(group.count, 4)

        self.c.post(
            reverse("livestock:yield_add"),
            {
                "group": group.pk,
                "log_date": date.today().isoformat(),
                "yield_type": "milk_liters",
                "quantity": "32.50",
                "revenue_amount": "1625.00",
                "feed_cost": "450.00",
            },
        )

        self.c.post(
            reverse("livestock:vaccine_add"),
            {
                "group": group.pk,
                "vaccine_name": "FMD Booster",
                "next_due_date": (date.today() + timedelta(days=5)).isoformat(),
                "vet_name": "Dr. Kumar",
                "cost": "300.00",
            },
        )
        sched = VaccinationSchedule.objects.get(group=group)

        # Other user cannot complete or delete this farmer's records
        self.assertEqual(
            self.c_other.post(reverse("livestock:vaccine_complete", kwargs={"pk": sched.pk})).status_code,
            404,
        )
        self.assertEqual(
            self.c_other.get(reverse("livestock:group_delete", kwargs={"pk": group.pk})).status_code,
            404,
        )

        self.c.post(reverse("livestock:vaccine_complete", kwargs={"pk": sched.pk}))
        sched.refresh_from_db()
        self.assertTrue(sched.is_completed)

        resp = self.c.get(reverse("livestock:hub"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Kangeyam Dairy Unit")
        self.assertEqual(resp.context["total_animals"], 4)
        self.assertEqual(resp.context["milk_liters"], Decimal("32.50"))
        self.assertEqual(resp.context["total_revenue"], Decimal("1625.00"))
        self.assertEqual(resp.context["total_costs"], Decimal("750.00"))
