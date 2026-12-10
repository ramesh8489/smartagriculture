"""
Weather API Service & Advisory Engine.

Integrates with OpenWeatherMap API using coordinates (latitude, longitude) of a farm.
Enforces:
  1. Configurable API settings via Django settings & environment variables.
  2. Strict policy: Never fabricate live weather data.
  3. Timeout handling, rate-limit (HTTP 429) handling, and network fault resilience.
  4. Caching with configurable TTL to respect rate limits.
  5. Clear stale-data identification when falling back to the last recorded observation.
  6. Location-based 5-day daily forecasts.
  7. Automated weather alerts dispatched to the notification hub.
  8. Smart weather-linked irrigation advisory.
"""

from datetime import date, datetime, timedelta
from decimal import Decimal
import logging
import requests
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone

from .models import WeatherRecord, WeatherForecast, WeatherAlert

logger = logging.getLogger(__name__)


class WeatherServiceError(Exception):
    """Base error for weather service operations."""
    pass


class WeatherConfigError(WeatherServiceError):
    """Raised when WEATHER_API_KEY or farm coordinates are missing."""
    pass


class WeatherTimeoutError(WeatherServiceError):
    """Raised when external API times out."""
    pass


class WeatherRateLimitError(WeatherServiceError):
    """Raised when external API returns HTTP 429 Rate Limit."""
    pass


def _get_api_config():
    """Returns validated API config from settings."""
    api_key = getattr(settings, "WEATHER_API_KEY", "")
    base_url = getattr(settings, "WEATHER_API_URL", "https://api.openweathermap.org/data/2.5")
    timeout = getattr(settings, "WEATHER_API_TIMEOUT_SECONDS", 8)
    cache_ttl = getattr(settings, "WEATHER_CACHE_TTL_SECONDS", 1800)
    return api_key, base_url, timeout, cache_ttl


def fetch_current_weather(farm, force_refresh=False):
    """
    Fetch live weather observation for a farm.
    
    If the API is unavailable, times out, or encounters rate limits:
      - Falls back to the latest recorded observation from DB (marked is_stale=True).
      - Never fabricates fake live numbers.
      - Returns (record, is_live, error_message).
    """
    api_key, base_url, timeout, cache_ttl = _get_api_config()
    cache_key = f"weather_current_farm_{farm.pk}"

    # Check memory cache if not force refreshing
    if not force_refresh:
        cached_record_id = cache.get(cache_key)
        if cached_record_id:
            try:
                record = WeatherRecord.objects.get(pk=cached_record_id)
                return record, True, None
            except WeatherRecord.DoesNotExist:
                pass

    # Verify prerequisites
    if not api_key:
        err = "Weather API key is not configured. Set the WEATHER_API_KEY environment variable to enable live data."
        fallback = WeatherRecord.objects.filter(farm=farm).first()
        return fallback, False, err

    if not (farm.latitude and farm.longitude):
        err = f"Farm '{farm.name}' does not have GPS coordinates (latitude/longitude) set."
        fallback = WeatherRecord.objects.filter(farm=farm).first()
        return fallback, False, err

    url = f"{base_url}/weather"
    params = {
        "lat": str(farm.latitude),
        "lon": str(farm.longitude),
        "appid": api_key,
        "units": "metric",
    }

    try:
        response = requests.get(url, params=params, timeout=timeout)
        if response.status_code == 429:
            raise WeatherRateLimitError("Weather API rate limit reached (HTTP 429). Please try again later.")
        response.raise_for_status()
        data = response.json()

        # Parse live fields
        temp = Decimal(str(round(data["main"]["temp"], 2)))
        feels_like = Decimal(str(round(data["main"].get("feels_like", data["main"]["temp"]), 2)))
        humidity = Decimal(str(data["main"]["humidity"]))
        rain = Decimal(str(data.get("rain", {}).get("1h", 0)))
        wind_kmph = Decimal(str(round(data.get("wind", {}).get("speed", 0) * 3.6, 2)))
        condition = data.get("weather", [{}])[0].get("main", "Clear")
        description = data.get("weather", [{}])[0].get("description", "")

        record = WeatherRecord.objects.create(
            farm=farm,
            temperature_celsius=temp,
            feels_like_celsius=feels_like,
            humidity_percent=humidity,
            rainfall_mm=rain,
            wind_speed_kmph=wind_kmph,
            condition=condition,
            condition_description=description,
            raw_api_response=data,
        )

        # Cache live record ID
        cache.set(cache_key, record.pk, cache_ttl)

        # Trigger threshold alerts
        check_and_raise_weather_alerts(record)

        return record, True, None

    except requests.exceptions.Timeout:
        logger.warning("Weather API request timed out for farm %s", farm.pk)
        fallback = WeatherRecord.objects.filter(farm=farm).first()
        return fallback, False, "Connection to weather service timed out. Showing last recorded observation."

    except WeatherRateLimitError as exc:
        logger.warning("Weather API rate-limited for farm %s: %s", farm.pk, exc)
        fallback = WeatherRecord.objects.filter(farm=farm).first()
        return fallback, False, str(exc)

    except requests.exceptions.RequestException as exc:
        logger.warning("Weather API request failed for farm %s: %s", farm.pk, exc)
        fallback = WeatherRecord.objects.filter(farm=farm).first()
        return fallback, False, f"Weather service unavailable ({exc}). Showing last recorded observation."


def fetch_forecast(farm, force_refresh=False):
    """
    Fetch 5-day weather forecast for a farm location.
    Aggregates 3-hour forecasts into daily summaries.
    Returns (forecast_list, is_live, error_message).
    """
    api_key, base_url, timeout, cache_ttl = _get_api_config()
    cache_key = f"weather_forecast_farm_{farm.pk}"

    if not force_refresh:
        if cache.get(cache_key):
            cached_forecasts = list(
                WeatherForecast.objects.filter(farm=farm, forecast_date__gte=date.today())[:5]
            )
            if cached_forecasts:
                return cached_forecasts, True, None

    if not api_key:
        fallback = list(WeatherForecast.objects.filter(farm=farm, forecast_date__gte=date.today())[:5])
        return fallback, False, "Weather API key not configured. Forecast unavailable."

    if not (farm.latitude and farm.longitude):
        fallback = list(WeatherForecast.objects.filter(farm=farm, forecast_date__gte=date.today())[:5])
        return fallback, False, "Farm coordinates missing. Forecast unavailable."

    url = f"{base_url}/forecast"
    params = {
        "lat": str(farm.latitude),
        "lon": str(farm.longitude),
        "appid": api_key,
        "units": "metric",
    }

    try:
        response = requests.get(url, params=params, timeout=timeout)
        if response.status_code == 429:
            raise WeatherRateLimitError("Weather API rate limit reached.")
        response.raise_for_status()
        data = response.json()

        # Group 3-hour entries by date
        daily_groups = {}
        for entry in data.get("list", []):
            dt_txt = entry.get("dt_txt", "")
            if not dt_txt:
                continue
            entry_date = datetime.strptime(dt_txt, "%Y-%m-%d %H:%M:%S").date()
            if entry_date not in daily_groups:
                daily_groups[entry_date] = []
            daily_groups[entry_date].append(entry)

        forecasts = []
        for f_date, entries in sorted(daily_groups.items())[:5]:
            temps = [e["main"]["temp"] for e in entries]
            humidities = [e["main"]["humidity"] for e in entries]
            rains = [e.get("rain", {}).get("3h", 0) for e in entries]
            conditions = [e["weather"][0]["main"] for e in entries if e.get("weather")]

            min_t = Decimal(str(round(min(temps), 2)))
            max_t = Decimal(str(round(max(temps), 2)))
            avg_h = Decimal(str(round(sum(humidities) / len(humidities), 2)))
            total_rain = Decimal(str(round(sum(rains), 2)))
            dominant_cond = max(set(conditions), key=conditions.count) if conditions else "Clear"

            forecast_obj, _ = WeatherForecast.objects.update_or_create(
                farm=farm,
                forecast_date=f_date,
                defaults={
                    "temp_min_celsius": min_t,
                    "temp_max_celsius": max_t,
                    "humidity_percent": avg_h,
                    "rainfall_expected_mm": total_rain,
                    "condition": dominant_cond,
                },
            )
            forecasts.append(forecast_obj)

        cache.set(cache_key, True, cache_ttl)
        return forecasts, True, None

    except Exception as exc:
        logger.warning("Forecast fetch failed for farm %s: %s", farm.pk, exc)
        fallback = list(WeatherForecast.objects.filter(farm=farm, forecast_date__gte=date.today())[:5])
        return fallback, False, f"Could not refresh live forecast ({exc})."


def check_and_raise_weather_alerts(record):
    """Evaluates weather observation thresholds and dispatches notifications."""
    from apps.alerts.models import notify

    # 1. Extreme Heat (> 40°C)
    if record.temperature_celsius and record.temperature_celsius >= Decimal("40.0"):
        title = f"Extreme Heat Warning ({record.temperature_celsius}°C)"
        desc = (
            f"Temperature at {record.farm.name} reached {record.temperature_celsius}°C. "
            f"Protect crops with timely mulching and evening irrigation."
        )
        WeatherAlert.objects.create(farm=record.farm, title=title, description=desc, severity="severe")
        notify(record.farm.farmer, "weather", title, desc, severity="critical")

    # 2. Heavy Rainfall (> 40 mm)
    if record.rainfall_mm and record.rainfall_mm >= Decimal("40.0"):
        title = f"Heavy Rainfall Warning ({record.rainfall_mm}mm)"
        desc = (
            f"{record.rainfall_mm}mm rainfall recorded at {record.farm.name}. "
            f"Check field drainage to prevent waterlogging and root rot."
        )
        WeatherAlert.objects.create(farm=record.farm, title=title, description=desc, severity="high")
        notify(record.farm.farmer, "weather", title, desc, severity="critical")

    # 3. High Winds (> 45 km/h)
    if record.wind_speed_kmph and record.wind_speed_kmph >= Decimal("45.0"):
        title = f"High Wind Warning ({record.wind_speed_kmph} km/h)"
        desc = (
            f"Strong winds of {record.wind_speed_kmph} km/h recorded at {record.farm.name}. "
            f"Stake tall crops (banana, sugarcane, maize) and suspend spray applications."
        )
        WeatherAlert.objects.create(farm=record.farm, title=title, description=desc, severity="medium")
        notify(record.farm.farmer, "weather", title, desc, severity="warning")


def get_smart_irrigation_advisory(farm, crop_cycle=None):
    """
    Generates smart weather-linked irrigation guidance for a farm.
    Inspects upcoming rainfall and evapotranspiration risks.
    """
    today = date.today()
    upcoming_forecasts = WeatherForecast.objects.filter(
        farm=farm, forecast_date__gte=today, forecast_date__lte=today + timedelta(days=3)
    ).order_by("forecast_date")

    total_rain_expected = sum(f.rainfall_expected_mm for f in upcoming_forecasts)
    rainy_days = [f for f in upcoming_forecasts if f.rainfall_expected_mm >= Decimal("5.0") or "rain" in f.condition.lower()]

    if rainy_days:
        first_rain = rainy_days[0]
        return {
            "action": "skip",
            "badge_class": "info",
            "title": "🌧️ Pause / Delay Irrigation Recommended",
            "reason": (
                f"Rainfall expected on {first_rain.forecast_date.strftime('%a, %b %d')} "
                f"(~{first_rain.rainfall_expected_mm}mm, condition: {first_rain.condition}). "
                f"Postpone scheduled irrigation to save water and avoid root saturation."
            ),
            "rain_expected_mm": total_rain_expected,
        }

    # Check for heat / dry conditions
    hot_days = [f for f in upcoming_forecasts if f.temp_max_celsius >= Decimal("38.0")]
    if hot_days:
        return {
            "action": "increase",
            "badge_class": "warning",
            "title": "☀️ High Evaporation Advisory",
            "reason": (
                f"Peak temperatures reaching {hot_days[0].temp_max_celsius}°C expected. "
                f"Irrigate during early morning or post-sunset hours to maximize soil absorption."
            ),
            "rain_expected_mm": Decimal("0"),
        }

    return {
        "action": "normal",
        "badge_class": "success",
        "title": "💧 Normal Weather Conditions",
        "reason": "Stable climate forecast. Proceed with your regular irrigation schedule.",
        "rain_expected_mm": total_rain_expected,
    }
