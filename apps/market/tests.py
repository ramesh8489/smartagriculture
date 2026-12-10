from datetime import date, timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from apps.crops.models import Crop
from apps.farmers.models import Farmer
from apps.alerts.models import Notification
from .models import Market, MarketPrice, PriceAlert
from .services import calculate_price_trends, compare_markets_for_crop, evaluate_active_price_alerts_for_price


class MarketPriceModelAndNormalizationTests(TestCase):
    """Tests for price storage, metadata fields, unit normalization, and integrity."""

    def setUp(self):
        self.market = Market.objects.create(
            name="Koyambedu Wholesale Market",
            location="Chennai",
            district="Chennai",
            state="Tamil Nadu",
            market_type="wholesale",
        )
        self.crop = Crop.objects.create(
            name="Tomato",
            category="vegetable",
            average_duration_days=90,
            water_requirement_mm=400,
        )

    def test_metadata_fields_persisted(self):
        obs_date = date(2026, 10, 5)
        price = MarketPrice.objects.create(
            market=self.market,
            crop=self.crop,
            date=obs_date,
            min_price_per_quintal=Decimal("2200.00"),
            max_price_per_quintal=Decimal("2600.00"),
            modal_price_per_quintal=Decimal("2450.00"),
            source="Official Agmarknet Mandi Bulletin",
            unit="quintal",
            currency="INR",
            is_estimate=False,
        )

        self.assertEqual(price.source, "Official Agmarknet Mandi Bulletin")
        self.assertEqual(price.market_location, "Chennai")  # auto-populated from market
        self.assertEqual(price.unit, "quintal")
        self.assertEqual(price.currency, "INR")
        self.assertFalse(price.is_estimate)
        self.assertEqual(price.price_per_kg, Decimal("24.50"))
        self.assertEqual(price.min_price_per_kg, Decimal("22.00"))
        self.assertEqual(price.max_price_per_kg, Decimal("26.00"))

    def test_unit_normalization_to_quintal(self):
        # 1 kg @ ₹25 -> ₹2500 / quintal
        self.assertEqual(MarketPrice.normalize_to_quintal(Decimal("25.00"), "kg"), Decimal("2500.00"))
        # 1 ton @ ₹25000 -> ₹2500 / quintal
        self.assertEqual(MarketPrice.normalize_to_quintal(Decimal("25000.00"), "ton"), Decimal("2500.00"))
        # quintal stays unchanged
        self.assertEqual(MarketPrice.normalize_to_quintal(Decimal("2500.00"), "quintal"), Decimal("2500.00"))

    def test_estimate_flag_distinguished_in_string_representation(self):
        price = MarketPrice.objects.create(
            market=self.market,
            crop=self.crop,
            date=date(2026, 10, 6),
            min_price_per_quintal=Decimal("2000.00"),
            max_price_per_quintal=Decimal("2400.00"),
            modal_price_per_quintal=Decimal("2200.00"),
            is_estimate=True,
        )
        self.assertIn("[ESTIMATE]", str(price))


class PriceTrendAndComparisonServicesTests(TestCase):
    """Tests for statistical trend calculations and cross-market comparisons."""

    def setUp(self):
        self.crop = Crop.objects.create(
            name="Wheat",
            category="cereal",
            average_duration_days=130,
            water_requirement_mm=450,
        )
        self.market1 = Market.objects.create(name="Mandi A", location="City A", state="Punjab")
        self.market2 = Market.objects.create(name="Mandi B", location="City B", state="Haryana")

        # 3 sequential observations for Mandi A
        MarketPrice.objects.create(
            market=self.market1,
            crop=self.crop,
            date=date.today() - timedelta(days=10),
            min_price_per_quintal=Decimal("2400.00"),
            max_price_per_quintal=Decimal("2600.00"),
            modal_price_per_quintal=Decimal("2500.00"),
        )
        MarketPrice.objects.create(
            market=self.market1,
            crop=self.crop,
            date=date.today() - timedelta(days=5),
            min_price_per_quintal=Decimal("2500.00"),
            max_price_per_quintal=Decimal("2750.00"),
            modal_price_per_quintal=Decimal("2600.00"),
        )
        MarketPrice.objects.create(
            market=self.market1,
            crop=self.crop,
            date=date.today() - timedelta(days=1),
            min_price_per_quintal=Decimal("2600.00"),
            max_price_per_quintal=Decimal("2850.00"),
            modal_price_per_quintal=Decimal("2750.00"),
        )

        # 1 observation for Mandi B (lower price)
        MarketPrice.objects.create(
            market=self.market2,
            crop=self.crop,
            date=date.today() - timedelta(days=1),
            min_price_per_quintal=Decimal("2300.00"),
            max_price_per_quintal=Decimal("2500.00"),
            modal_price_per_quintal=Decimal("2400.00"),
        )

    def test_calculate_price_trends_computation(self):
        trends = calculate_price_trends(crop=self.crop, market=self.market1, days=30)
        self.assertTrue(trends["has_data"])
        self.assertEqual(trends["total_records"], 3)
        self.assertEqual(trends["current_modal_price"], Decimal("2750.00"))
        self.assertEqual(trends["previous_modal_price"], Decimal("2600.00"))
        self.assertEqual(trends["price_change"], Decimal("150.00"))
        self.assertEqual(trends["trend_direction"], "up")
        self.assertEqual(trends["period_min"], Decimal("2500.00"))
        self.assertEqual(trends["period_max"], Decimal("2750.00"))
        self.assertEqual(trends["period_spread"], Decimal("250.00"))

    def test_trends_with_empty_dataset_does_not_hallucinate(self):
        empty_crop = Crop.objects.create(
            name="Empty Crop", category="other", average_duration_days=60, water_requirement_mm=200
        )
        trends = calculate_price_trends(crop=empty_crop, days=30)
        self.assertFalse(trends["has_data"])
        self.assertEqual(trends["chart_labels"], [])
        self.assertIsNone(trends["current_modal_price"])
        self.assertEqual(trends["trend_direction"], "no_data")

    def test_cross_mandi_comparison_identifies_best_mandi(self):
        comparison = compare_markets_for_crop(crop=self.crop)
        self.assertTrue(comparison["has_data"])
        self.assertEqual(comparison["total_markets"], 2)
        # Mandi A has latest ₹2750, Mandi B has ₹2400
        self.assertEqual(comparison["best_mandi"].market, self.market1)
        self.assertEqual(comparison["lowest_mandi"].market, self.market2)
        self.assertEqual(comparison["price_spread"], Decimal("350.00"))


class PriceAlertsAndNotificationTests(TestCase):
    """Tests for configurable target-price alerts and notifications."""

    def setUp(self):
        self.farmer1 = Farmer.objects.create_user(
            username="alert_farmer1", password="password123", phone_number="9876543210"
        )
        self.farmer2 = Farmer.objects.create_user(
            username="alert_farmer2", password="password123", phone_number="9876543211"
        )
        self.crop = Crop.objects.create(
            name="Rice (Paddy)", category="cereal", average_duration_days=120, water_requirement_mm=1200
        )
        self.market = Market.objects.create(
            name="Thanjavur Mandi", location="Thanjavur", district="Thanjavur", state="Tamil Nadu"
        )

    def test_alert_triggered_when_price_crosses_threshold(self):
        # Farmer sets alert for Rice >= ₹2500/quintal
        alert = PriceAlert.objects.create(
            farmer=self.farmer1,
            crop=self.crop,
            market=self.market,
            target_price=Decimal("2500.00"),
            unit="quintal",
            condition="above",
        )

        # Market price below target
        low_price = MarketPrice.objects.create(
            market=self.market,
            crop=self.crop,
            date=date.today() - timedelta(days=2),
            min_price_per_quintal=Decimal("2300.00"),
            max_price_per_quintal=Decimal("2450.00"),
            modal_price_per_quintal=Decimal("2400.00"),
        )
        self.assertFalse(alert.evaluate_against_price(low_price))
        self.assertFalse(alert.triggered)

        # Price surges to ₹2550/quintal (met!)
        high_price = MarketPrice.objects.create(
            market=self.market,
            crop=self.crop,
            date=date.today(),
            min_price_per_quintal=Decimal("2450.00"),
            max_price_per_quintal=Decimal("2600.00"),
            modal_price_per_quintal=Decimal("2550.00"),
        )
        self.assertTrue(alert.evaluate_against_price(high_price))
        alert.refresh_from_db()
        self.assertTrue(alert.triggered)
        self.assertIsNotNone(alert.last_triggered_at)

        # Notification dispatched to farmer
        self.assertTrue(
            Notification.objects.filter(farmer=self.farmer1, notification_type="market").exists()
        )

    def test_target_price_in_kg_normalized_correctly(self):
        # Target ₹26.00 / kg -> ₹2600 / quintal
        alert = PriceAlert.objects.create(
            farmer=self.farmer1,
            crop=self.crop,
            target_price=Decimal("26.00"),
            unit="kg",
            condition="above",
        )
        self.assertEqual(alert.target_price_quintal, Decimal("2600.00"))

    def test_multi_tenant_isolation_farmer2_cannot_delete_farmer1_alert(self):
        alert = PriceAlert.objects.create(
            farmer=self.farmer1,
            crop=self.crop,
            target_price=Decimal("2500.00"),
            unit="quintal",
        )

        self.client.login(username="alert_farmer2", password="password123")
        delete_url = reverse("market:alert_delete", kwargs={"pk": alert.pk})
        response = self.client.post(delete_url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(PriceAlert.objects.filter(pk=alert.pk).exists())


class MarketViewsTests(TestCase):
    """Tests for UI pages, filters, comparison, trends, and alert management."""

    def setUp(self):
        self.farmer = Farmer.objects.create_user(
            username="view_farmer", password="password123", phone_number="9876543222"
        )
        self.crop = Crop.objects.create(
            name="Maize", category="cereal", average_duration_days=100, water_requirement_mm=500
        )
        self.market = Market.objects.create(
            name="Salem Yard", location="Salem", state="Tamil Nadu"
        )
        MarketPrice.objects.create(
            market=self.market,
            crop=self.crop,
            date=date.today(),
            min_price_per_quintal=Decimal("2100.00"),
            max_price_per_quintal=Decimal("2350.00"),
            modal_price_per_quintal=Decimal("2250.00"),
            source="Agmarknet",
        )

    def test_price_list_view_renders_table_and_filters(self):
        response = self.client.get(reverse("market:price_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Maize")
        self.assertContains(response, "Salem Yard")
        self.assertContains(response, "2250")

    def test_price_comparison_view_renders(self):
        response = self.client.get(reverse("market:comparison"), {"crop": self.crop.pk})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Cross-Mandi Price Comparison")
        self.assertContains(response, "Salem Yard")

    def test_price_trend_view_renders_chart(self):
        response = self.client.get(reverse("market:trend"), {"crop": self.crop.pk})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "priceTrendChart")
        self.assertContains(response, "2250")

    def test_alert_create_and_list_flow(self):
        self.client.login(username="view_farmer", password="password123")
        create_url = reverse("market:alert_create")

        # Post new alert
        response = self.client.post(
            create_url,
            {
                "crop": self.crop.pk,
                "market": self.market.pk,
                "condition": "above",
                "target_price": "2200.00",
                "unit": "quintal",
            },
        )
        self.assertEqual(response.status_code, 302)

        # Verify created
        alert = PriceAlert.objects.filter(farmer=self.farmer).first()
        self.assertIsNotNone(alert)
        self.assertEqual(alert.target_price, Decimal("2200.00"))
        # Immediately met since current price is 2250 >= 2200
        self.assertTrue(alert.triggered)

        # List view
        list_response = self.client.get(reverse("market:alert_list"))
        self.assertEqual(list_response.status_code, 200)
        self.assertContains(list_response, "Maize")
        self.assertContains(list_response, "Salem Yard")
