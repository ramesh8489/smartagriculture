from datetime import date, timedelta
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse

from apps.farmers.models import Farmer, Farm
from .models import (
    LivestockGroup,
    AnimalRecord,
    DailyYieldLog,
    BreedingRecord,
    VaccinationSchedule,
    LivestockSale,
    SPECIES_META,
)


class AdvancedLivestockTests(TestCase):
    def setUp(self):
        self.farmer = Farmer.objects.create_user(username="adv_farmer", password="password123")
        self.other = Farmer.objects.create_user(username="adv_other", password="password123")
        self.farm = Farm.objects.create(farmer=self.farmer, name="Integrated Agri Farm", area_in_acres=Decimal("5.00"))
        self.c = Client()
        self.c.login(username="adv_farmer", password="password123")
        self.c_other = Client()
        self.c_other.login(username="adv_other", password="password123")

    def test_all_species_workspaces_render_cleanly(self):
        hub = self.c.get(reverse("livestock:hub"))
        self.assertEqual(hub.status_code, 200)
        for slug in SPECIES_META:
            url = reverse("livestock:species", kwargs={"species": slug})
            self.assertContains(hub, url)
            resp = self.c.get(url)
            self.assertEqual(resp.status_code, 200, f"Species page failed for {slug}")
            self.assertContains(resp, SPECIES_META[slug]["tamil"])

    def test_cow_pig_goat_hen_full_management_workflow(self):
        # 1. Create Cow shed & individual tagged Cow
        self.c.post(
            reverse("livestock:group_add") + "?species=cow",
            {
                "farm": self.farm.pk,
                "animal_type": "cow",
                "sub_category": "Native A2 Dairy",
                "breed": "Kangeyam (Native TN)",
                "name": "Kangeyam Dairy Shed",
                "count": 4,
                "shed_location": "Barn A",
                "health_status": "healthy",
                "species": "cow",
            },
        )
        cow_group = LivestockGroup.objects.get(farmer=self.farmer, animal_type="cow")
        self.assertEqual(cow_group.sub_category, "Native A2 Dairy")

        # Category filter inside Cow workspace
        filtered_resp = self.c.get(
            reverse("livestock:species", kwargs={"species": "cow"}),
            {"category": "Native A2 Dairy"},
        )
        self.assertContains(filtered_resp, "Kangeyam Dairy Shed")

        # Hen categories (Country Chicken, Egg Layers, Broiler)
        self.c.post(
            reverse("livestock:group_add") + "?species=hen",
            {
                "animal_type": "hen",
                "sub_category": "Country Chicken / Nattu Kozhi",
                "breed": "Aseel / Peruvidai (Nattu Kozhi)",
                "name": "Nattu Kozhi Shed 1",
                "count": 40,
                "health_status": "healthy",
                "species": "hen",
            },
        )
        hen_resp = self.c.get(reverse("livestock:species", kwargs={"species": "hen"}))
        self.assertContains(hen_resp, "Nattu Kozhi Shed 1")
        self.assertContains(hen_resp, "Kadaknath / Specialty")

        self.c.post(
            reverse("livestock:animal_add") + "?species=cow",
            {
                "group": cow_group.pk,
                "tag_id": "COW-001",
                "nickname": "Lakshmi",
                "gender": "female",
                "purpose": "dairy",
                "weight_kg": "380.00",
                "purchase_price": "45000.00",
                "status": "lactating",
                "species": "cow",
            },
        )
        cow_tag = AnimalRecord.objects.get(tag_id="COW-001")

        # 2. Morning + Evening milk auto-sums into quantity
        self.c.post(
            reverse("livestock:yield_add") + "?species=cow",
            {
                "group": cow_group.pk,
                "animal": cow_tag.pk,
                "log_date": date.today().isoformat(),
                "yield_type": "milk_liters",
                "morning_qty": "10.50",
                "evening_qty": "9.50",
                "fat_pct": "4.60",
                "feed_type": "Green Fodder + Concentrate",
                "feed_quantity_kg": "25.00",
                "feed_cost": "400.00",
                "revenue_amount": "1000.00",
                "species": "cow",
            },
        )
        y_log = DailyYieldLog.objects.get(group=cow_group)
        self.assertEqual(y_log.quantity, Decimal("20.00"))

        # 3. Breeding + Farrowing for Pig
        self.c.post(
            reverse("livestock:group_add") + "?species=pig",
            {
                "animal_type": "pig",
                "name": "Yorkshire Pigsty 1",
                "breed": "Large White Yorkshire",
                "count": 6,
                "health_status": "healthy",
                "species": "pig",
            },
        )
        pig_group = LivestockGroup.objects.get(farmer=self.farmer, animal_type="pig")
        self.c.post(
            reverse("livestock:breeding_add") + "?species=pig",
            {
                "group": pig_group.pk,
                "event_type": "birth_delivery",
                "service_date": (date.today() - timedelta(days=114)).isoformat(),
                "expected_delivery_date": date.today().isoformat(),
                "offspring_count": 8,
                "status": "confirmed",
                "species": "pig",
            },
        )
        breed = BreedingRecord.objects.get(group=pig_group)
        self.c.post(reverse("livestock:breeding_complete", kwargs={"pk": breed.pk}))
        breed.refresh_from_db()
        self.assertEqual(breed.status, "delivered")

        # 4. Vaccine & Sale for Goat
        self.c.post(
            reverse("livestock:group_add") + "?species=goat",
            {
                "animal_type": "goat",
                "sub_category": "Doe / Breeding Female",
                "name": "Tellicherry Goat Pen",
                "breed": "Tellicherry (Thalassery)",
                "count": 10,
                "health_status": "healthy",
                "species": "goat",
            },
        )
        goat_group = LivestockGroup.objects.get(farmer=self.farmer, animal_type="goat")
        self.c.post(
            reverse("livestock:vaccine_add") + "?species=goat",
            {
                "group": goat_group.pk,
                "record_kind": "vaccination",
                "vaccine_name": "PPR Vaccine",
                "next_due_date": date.today().isoformat(),
                "cost": "250.00",
                "species": "goat",
            },
        )
        self.c.post(
            reverse("livestock:sale_add") + "?species=goat",
            {
                "group": goat_group.pk,
                "sale_date": date.today().isoformat(),
                "sale_category": "live_animal",
                "buyer_name": "Erode Livestock Mandi",
                "quantity": "2.00",
                "unit_label": "heads",
                "total_amount": "18000.00",
                "payment_status": "paid",
                "species": "goat",
            },
        )

        # 5. Fish / Aquaculture pond & harvest check
        self.c.post(
            reverse("livestock:group_add") + "?species=fish",
            {
                "animal_type": "fish",
                "sub_category": "Freshwater Carp Culture",
                "breed": "Rohu",
                "name": "Carp Pond 1",
                "count": 500,
                "health_status": "healthy",
                "species": "fish",
            },
        )
        fish_resp = self.c.get(reverse("livestock:species", kwargs={"species": "fish"}))
        self.assertContains(fish_resp, "Carp Pond 1")
        self.assertContains(fish_resp, "Biofloc / Tank Farming")

        # Verify totals on Hub & Goat workspace
        hub_resp = self.c.get(reverse("livestock:hub"))
        self.assertEqual(hub_resp.context["total_animals"], 560)
        self.assertEqual(hub_resp.context["milk_liters"], Decimal("20.00"))
        self.assertEqual(hub_resp.context["total_revenue"], Decimal("19000.00"))
        self.assertEqual(hub_resp.context["total_costs"], Decimal("650.00"))

        # Ownership isolation
        self.assertEqual(
            self.c_other.get(reverse("livestock:animal_edit", kwargs={"pk": cow_tag.pk})).status_code,
            404,
        )
        self.assertEqual(
            self.c_other.post(reverse("livestock:breeding_complete", kwargs={"pk": breed.pk})).status_code,
            404,
        )
