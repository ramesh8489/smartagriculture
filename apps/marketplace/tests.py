from datetime import date
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse

from apps.farmers.models import Farmer
from apps.crops.models import Crop
from .models import HarvestListing, BuyerOrder


class MarketplaceOrderWorkflowTests(TestCase):
    def setUp(self):
        self.seller = Farmer.objects.create_user(username="mkt_seller", password="password123")
        self.buyer = Farmer.objects.create_user(username="mkt_buyer", password="password123", phone_number="9988776655")
        self.crop = Crop.objects.create(name="Tomato", category="vegetable", average_duration_days=90)
        self.c_seller = Client()
        self.c_seller.login(username="mkt_seller", password="password123")
        self.c_buyer = Client()
        self.c_buyer.login(username="mkt_buyer", password="password123")

    def test_publish_order_and_accept_deducts_stock(self):
        self.c_seller.post(
            reverse("marketplace:sell"),
            {
                "crop": self.crop.pk,
                "title": "Fresh Coimbatore Tomatoes",
                "available_quantity_kg": "500.00",
                "price_per_kg": "28.00",
                "quality_grade": "grade_a",
                "harvest_date": date.today().isoformat(),
                "location": "Coimbatore",
            },
        )
        listing = HarvestListing.objects.get(farmer=self.seller)

        # Buyer cannot order more than available
        bad_order = self.c_buyer.post(
            reverse("marketplace:order", kwargs={"pk": listing.pk}),
            {"buyer_name": "Kavin Traders", "buyer_phone": "9988776655", "quantity_kg": "700.00", "offered_price_per_kg": "28.00"},
        )
        self.assertEqual(bad_order.status_code, 200)
        self.assertEqual(BuyerOrder.objects.count(), 0)

        # Valid order
        self.c_buyer.post(
            reverse("marketplace:order", kwargs={"pk": listing.pk}),
            {"buyer_name": "Kavin Traders", "buyer_phone": "9988776655", "quantity_kg": "200.00", "offered_price_per_kg": "29.00"},
        )
        order = BuyerOrder.objects.get(listing=listing)

        # Unauthorized user cannot accept
        self.assertEqual(
            self.c_buyer.post(reverse("marketplace:order_status", kwargs={"pk": order.pk}), {"status": "accepted"}).status_code,
            403,
        )

        # Seller accepts -> deducts 200 kg -> 300 kg remaining
        self.c_seller.post(reverse("marketplace:order_status", kwargs={"pk": order.pk}), {"status": "accepted"})
        listing.refresh_from_db()
        order.refresh_from_db()
        self.assertEqual(listing.available_quantity_kg, Decimal("300.00"))
        self.assertEqual(order.status, "accepted")
