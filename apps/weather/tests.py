from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import patch, MagicMock
import requests
from django.core.cache import cache
from django.test import TestCase, Client, override_settings
from django.urls import reverse

from apps.farmers.models import Farmer, Farm
from apps.weather.models import WeatherRecord, WeatherForecast, WeatherAlert
from apps.weather.services import (
    fetch_current_weather,
    fetch_forecast,
    check_and_raise_weather_alerts,
    get_smart_irrigation_advisory,
    WeatherRateLimitError,
)


class WeatherAPIServiceTests(TestCase):
    """Tests weather service with mocked external API responses, timeouts, and rate limits."""

    def setUp(self):
        cache.clear()
        self.farmer = Farmer.objects.create_user(
            username="weatherfarmer", password="password123", email="farmer@test.com"
        )
        self.farm = Farm.objects.create(
            farmer=self.farmer,
            name="Green Valley",
            area_in_acres=Decimal("15.00"),
            latitude=Decimal("13.082700"),
            longitude=Decimal("80.270700"),
        )

    @override_settings(WEATHER_API_KEY="test-mock-key")
    @patch("requests.get")
    def test_fetch_current_weather_live_success(self, mock_get):
        """Live weather API returns valid data, parses correctly, and creates WeatherRecord."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "main": {"temp": 28.4, "feels_like": 31.0, "humidity": 72},
            "weather": [{"main": "Clouds", "description": "broken clouds"}],
            "wind": {"speed": 4.5},
            "rain": {"1h": 2.5},
        }
        mock_get.return_value = mock_response

        record, is_live, err = fetch_current_weather(self.farm, force_refresh=True)

        self.assertTrue(is_live)
        self.assertIsNone(err)
        self.assertIsNotNone(record)
        self.assertEqual(record.temperature_celsius, Decimal("28.40"))
        self.assertEqual(record.humidity_percent, Decimal("72.00"))
        self.assertEqual(record.rainfall_mm, Decimal("2.50"))
        self.assertEqual(record.condition, "Clouds")

    @override_settings(WEATHER_API_KEY="test-mock-key")
    @patch("requests.get")
    def test_fetch_forecast_live_success(self, mock_get):
        """Forecast API parses 3-hour forecasts into 5-day daily records."""
        today = date.today()
        mock_response = MagicMock()
        mock_response.status_code = 200

        # Construct 3 days of 3-hour chunks
        chunks = []
        for d in range(3):
            day_str = (today + timedelta(days=d)).strftime("%Y-%m-%d")
            chunks.append({
                "dt_txt": f"{day_str} 12:00:00",
                "main": {"temp": 32.0, "humidity": 65},
                "weather": [{"main": "Clear"}],
                "rain": {"3h": 0},
            })
            chunks.append({
                "dt_txt": f"{day_str} 18:00:00",
                "main": {"temp": 26.0, "humidity": 80},
                "weather": [{"main": "Rain"}],
                "rain": {"3h": 12.0},
            })

        mock_response.json.return_value = {"list": chunks}
        mock_get.return_value = mock_response

        forecasts, is_live, err = fetch_forecast(self.farm, force_refresh=True)

        self.assertTrue(is_live)
        self.assertIsNone(err)
        self.assertEqual(len(forecasts), 3)

        first = forecasts[0]
        self.assertEqual(first.temp_min_celsius, Decimal("26.00"))
        self.assertEqual(first.temp_max_celsius, Decimal("32.00"))
        self.assertEqual(first.rainfall_expected_mm, Decimal("12.00"))

    @override_settings(WEATHER_API_KEY="test-mock-key")
    @patch("requests.get")
    def test_timeout_handling_graceful_fallback(self, mock_get):
        """API timeout returns the last known database observation with a stale data warning."""
        # Pre-seed an existing observation
        existing_record = WeatherRecord.objects.create(
            farm=self.farm,
            temperature_celsius=Decimal("30.00"),
            humidity_percent=Decimal("60.00"),
            condition="Clear",
        )

        mock_get.side_effect = requests.exceptions.Timeout("Connection timed out")

        record, is_live, err = fetch_current_weather(self.farm, force_refresh=True)

        self.assertFalse(is_live)
        self.assertIn("timed out", err.lower())
        self.assertEqual(record.pk, existing_record.pk)

    @override_settings(WEATHER_API_KEY="test-mock-key")
    @patch("requests.get")
    def test_rate_limit_429_handling(self, mock_get):
        """API rate limit (HTTP 429) is handled gracefully without crashing."""
        mock_response = MagicMock()
        mock_response.status_code = 429
        mock_get.return_value = mock_response

        record, is_live, err = fetch_current_weather(self.farm, force_refresh=True)
        self.assertFalse(is_live)
        self.assertIn("rate limit", err.lower())

    @override_settings(WEATHER_API_KEY="")
    @patch("requests.get")
    def test_no_api_key_never_fabricates_data_when_offline(self, mock_get):
        """When Open-Meteo is unreachable and no API key is set, system never fabricates fake data."""
        mock_get.side_effect = requests.exceptions.ConnectionError("Network unreachable")
        initial_count = WeatherRecord.objects.count()
        record, is_live, err = fetch_current_weather(self.farm, force_refresh=True)

        self.assertFalse(is_live)
        self.assertIsNone(record)
        self.assertIn("unavailable", err.lower())
        self.assertEqual(WeatherRecord.objects.count(), initial_count)

    @override_settings(WEATHER_API_KEY="")
    @patch("requests.get")
    def test_open_meteo_live_weather_and_auto_geocoding(self, mock_get):
        """Without API key, auto-geocodes Indian district and fetches live Open-Meteo weather + 5-day forecast."""
        farm_no_coords = Farm.objects.create(
            farmer=self.farmer,
            name="Salem Mango Farm",
            area_in_acres=Decimal("6.00"),
            district="Salem",
            state="Tamil Nadu",
        )

        geo_resp = MagicMock()
        geo_resp.status_code = 200
        geo_resp.json.return_value = {
            "results": [
                {"name": "Salem", "admin1": "Oregon", "country_code": "US", "latitude": 44.94, "longitude": -123.03},
                {"name": "Salem", "admin1": "Tamil Nadu", "country_code": "IN", "latitude": 11.6538, "longitude": 78.1554},
            ]
        }

        today = date.today()
        meteo_resp = MagicMock()
        meteo_resp.status_code = 200
        meteo_resp.json.return_value = {
            "current": {
                "temperature_2m": 31.2,
                "apparent_temperature": 33.4,
                "relative_humidity_2m": 64,
                "rain": 0.0,
                "weather_code": 2,
                "wind_speed_10m": 12.5,
            },
            "daily": {
                "time": [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(5)],
                "temperature_2m_max": [33.0, 32.5, 31.0, 30.5, 32.0],
                "temperature_2m_min": [23.0, 22.8, 22.5, 22.0, 22.4],
                "precipitation_sum": [0.0, 4.2, 12.0, 0.0, 0.0],
                "relative_humidity_2m_mean": [62, 68, 75, 65, 63],
                "weather_code": [1, 2, 61, 0, 1],
            },
        }

        mock_get.side_effect = [geo_resp, meteo_resp, meteo_resp]

        record, is_live, err = fetch_current_weather(farm_no_coords, force_refresh=True)
        self.assertTrue(is_live)
        self.assertIsNone(err)
        self.assertEqual(record.temperature_celsius, Decimal("31.20"))
        self.assertEqual(record.condition, "Clouds")

        farm_no_coords.refresh_from_db()
        self.assertEqual(farm_no_coords.latitude, Decimal("11.653800"))
        self.assertEqual(farm_no_coords.longitude, Decimal("78.155400"))

        forecasts, fc_live, fc_err = fetch_forecast(farm_no_coords, force_refresh=True)
        self.assertTrue(fc_live)
        self.assertEqual(len(forecasts), 5)
        self.assertEqual(forecasts[2].condition, "Rain")

    def test_weather_alerts_trigger_on_extreme_thresholds(self):
        """Extreme temperatures (>40°C) or heavy downpours (>40mm) trigger WeatherAlerts."""
        record = WeatherRecord.objects.create(
            farm=self.farm,
            temperature_celsius=Decimal("43.50"),  # Extreme Heat
            humidity_percent=Decimal("40.00"),
            rainfall_mm=Decimal("55.00"),  # Heavy Rain
            condition="Thunderstorm",
        )

        check_and_raise_weather_alerts(record)

        alerts = WeatherAlert.objects.filter(farm=self.farm)
        self.assertGreaterEqual(alerts.count(), 2)

        heat_alert = alerts.filter(severity="severe").first()
        self.assertIsNotNone(heat_alert)
        self.assertIn("Extreme Heat", heat_alert.title)

        rain_alert = alerts.filter(severity="high").first()
        self.assertIsNotNone(rain_alert)
        self.assertIn("Heavy Rainfall", rain_alert.title)

    def test_smart_irrigation_advisory_rain_delay(self):
        """When rain is expected in 5-day forecast, smart advisory recommends pausing irrigation."""
        today = date.today()
        WeatherForecast.objects.create(
            farm=self.farm,
            forecast_date=today + timedelta(days=1),
            temp_min_celsius=Decimal("24.00"),
            temp_max_celsius=Decimal("29.00"),
            rainfall_expected_mm=Decimal("18.50"),
            condition="Rain",
        )

        advisory = get_smart_irrigation_advisory(self.farm)
        self.assertEqual(advisory["action"], "skip")
        self.assertIn("Pause / Delay", advisory["title"])
        self.assertIn("Rainfall expected", advisory["reason"])


class WeatherViewIntegrationTests(TestCase):
    """Verifies access permissions and UI interactions in weather views."""

    def setUp(self):
        self.client = Client()
        self.farmer = Farmer.objects.create_user(username="raju", password="password123")
        self.client.login(username="raju", password="password123")
        self.farm = Farm.objects.create(farmer=self.farmer, name="Raju Farm", area_in_acres=Decimal("10.00"))

    @patch("apps.weather.views.fetch_place_weather_snapshot")
    @patch("apps.weather.views.fetch_forecast")
    @patch("apps.weather.views.fetch_current_weather")
    def test_weather_list_view_renders_cleanly(self, mock_cur, mock_fc, mock_place):
        """Weather list page renders HTTP 200 with farm cards, live district snapshot, and advisory."""
        mock_cur.return_value = (None, False, None)
        mock_fc.return_value = ([], False, None)
        mock_place.return_value = (None, "Offline in test")
        response = self.client.get(reverse("weather:list"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "weather/weather_list.html")
        self.assertEqual(len(response.context["farm_weather_data"]), 1)

    def test_dismiss_weather_alert(self):
        """Farmer can dismiss / acknowledge an active weather alert."""
        alert = WeatherAlert.objects.create(
            farm=self.farm, title="Gale Alert", description="High wind", is_read=False
        )
        url = reverse("weather:alert_dismiss", kwargs={"alert_id": alert.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)

        alert.refresh_from_db()
        self.assertTrue(alert.is_read)

    def test_direct_gps_geocoding_lookup(self):
        """Direct 'lat, lon' coordinates resolve without external geocoding API calls."""
        from apps.weather.services import geocode_location

        label, lat, lon = geocode_location("11.0168, 76.9558", state="Tamil Nadu")
        self.assertIn("GPS", label)
        self.assertEqual(lat, Decimal("11.016800"))
        self.assertEqual(lon, Decimal("76.955800"))
