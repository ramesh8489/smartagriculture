from datetime import date
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse

from apps.farmers.models import Farmer, Farm
from apps.crops.models import Crop
from .models import SoilTestReport
from .services import evaluate_soil_report


class SoilHealthAndNPKTests(TestCase):
    def setUp(self):
        self.farmer_a = Farmer.objects.create_user(username="soil_a", password="password123")
        self.farmer_b = Farmer.objects.create_user(username="soil_b", password="password123")
        self.farm_a = Farm.objects.create(farmer=self.farmer_a, name="Delta Field", area_in_acres=Decimal("3.00"))
        self.crop = Crop.objects.create(name="Rice (Paddy)", category="cereal", average_duration_days=120)
        self.client_a = Client()
        self.client_a.login(username="soil_a", password="password123")
        self.client_b = Client()
        self.client_b.login(username="soil_b", password="password123")

    def test_soil_report_creation_and_npk_calculation(self):
        resp = self.client_a.post(
            reverse("soil:add"),
            {
                "farm": self.farm_a.pk,
                "target_crop": self.crop.pk,
                "sample_date": date.today().isoformat(),
                "lab_name": "Thanjavur Soil Lab",
                "ph_level": "6.50",
                "nitrogen_kg_ha": "220.00",
                "phosphorus_kg_ha": "8.50",
                "potassium_kg_ha": "180.00",
                "organic_carbon_pct": "0.42",
            },
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        report = SoilTestReport.objects.get(farm=self.farm_a)
        analysis = evaluate_soil_report(report)
        self.assertEqual(analysis["n_rating"][0], "Low")
        self.assertEqual(analysis["p_rating"][0], "Low")
        self.assertGreater(analysis["dosage_per_acre"]["urea_kg"], 0)
        self.assertEqual(analysis["dosage_total_farm"]["acres"], 3.0)

    def test_soil_report_ownership_isolation(self):
        report = SoilTestReport.objects.create(
            farmer=self.farmer_a,
            farm=self.farm_a,
            sample_date=date.today(),
            ph_level=Decimal("6.80"),
            nitrogen_kg_ha=Decimal("300.00"),
            phosphorus_kg_ha=Decimal("15.00"),
            potassium_kg_ha=Decimal("160.00"),
        )
        self.assertEqual(
            self.client_b.get(reverse("soil:detail", kwargs={"pk": report.pk})).status_code,
            404,
        )
