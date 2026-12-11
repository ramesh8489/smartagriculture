from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse

from apps.farmers.models import Farmer, Farm
from .models import GovernmentScheme, SchemeApplication


class SchemesWorkflowTests(TestCase):
    def setUp(self):
        self.farmer = Farmer.objects.create_user(username="scheme_farmer", password="password123", role="farmer")
        self.officer = Farmer.objects.create_user(username="scheme_officer", password="password123", role="officer")
        self.farm = Farm.objects.create(
            farmer=self.farmer, name="Cauvery Plot", area_in_acres=Decimal("4.00"), district="Thanjavur"
        )
        self.scheme = GovernmentScheme.objects.create(
            title="PM-KISAN Income Support",
            code="PMKISAN",
            category="income_support",
            provider="Central Government",
            benefit_summary="₹6,000 annual income support in 3 installments",
            max_benefit_amount=Decimal("6000.00"),
            eligibility_criteria="Small and marginal landholding farmers",
        )
        self.c_farmer = Client()
        self.c_farmer.login(username="scheme_farmer", password="password123")
        self.c_officer = Client()
        self.c_officer.login(username="scheme_officer", password="password123")

    def test_farmer_can_view_and_apply_for_scheme(self):
        resp = self.c_farmer.get(reverse("schemes:list"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "PM-KISAN")

        apply_resp = self.c_farmer.post(
            reverse("schemes:apply", kwargs={"pk": self.scheme.pk}),
            {"farm": self.farm.pk, "requested_amount": "6000.00", "notes": "Aadhaar seeded"},
            follow=True,
        )
        self.assertEqual(apply_resp.status_code, 200)
        self.assertEqual(SchemeApplication.objects.count(), 1)

    def test_farmer_cannot_create_scheme_or_review(self):
        self.assertEqual(self.c_farmer.get(reverse("schemes:add")).status_code, 403)
        app_obj = SchemeApplication.objects.create(
            scheme=self.scheme, farmer=self.farmer, requested_amount=Decimal("6000.00")
        )
        self.assertEqual(
            self.c_farmer.post(reverse("schemes:review", kwargs={"pk": app_obj.pk}), {"status": "approved"}).status_code,
            403,
        )

    def test_officer_can_approve_scheme_application(self):
        app_obj = SchemeApplication.objects.create(
            scheme=self.scheme, farmer=self.farmer, requested_amount=Decimal("6000.00")
        )
        resp = self.c_officer.post(
            reverse("schemes:review", kwargs={"pk": app_obj.pk}),
            {"status": "approved", "review_remarks": "Land verified"},
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        app_obj.refresh_from_db()
        self.assertEqual(app_obj.status, "approved")
        self.assertEqual(app_obj.reviewer, self.officer)
