"""
Weather API Service & Advisory Engine.

Supports:
  1. OpenWeatherMap API when WEATHER_API_KEY is configured.
  2. Open-Meteo Live Weather & Geocoding API (100% real-time, zero API key needed) by default.
  3. Automatic farm district/state geocoding when GPS coordinates aren't entered manually.
  4. Strict policy: Never fabricate live weather data; fall back to cached/DB observations on error.
  5. Timeout, HTTP 429 rate-limit, and network fault resilience.
  6. Automated extreme weather alerts & smart irrigation advisories.
"""

from datetime import date, datetime, timedelta
from decimal import Decimal
import logging
import requests
from django.conf import settings
from django.core.cache import cache

from .models import WeatherRecord, WeatherForecast, WeatherAlert

logger = logging.getLogger(__name__)

OPEN_METEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
OPEN_METEO_GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"

STATE_CAPITAL_FALLBACKS = {
    "tamil nadu": ("Chennai", Decimal("13.082700"), Decimal("80.270700")),
    "kerala": ("Thiruvananthapuram", Decimal("8.524100"), Decimal("76.936600")),
    "karnataka": ("Bengaluru", Decimal("12.971600"), Decimal("77.594600")),
    "andhra pradesh": ("Vijayawada", Decimal("16.506200"), Decimal("80.648000")),
    "telangana": ("Hyderabad", Decimal("17.385000"), Decimal("78.486700")),
    "maharashtra": ("Pune", Decimal("18.520400"), Decimal("73.856700")),
    "punjab": ("Ludhiana", Decimal("30.901000"), Decimal("75.857300")),
    "haryana": ("Karnal", Decimal("29.685700"), Decimal("76.990500")),
    "uttar pradesh": ("Lucknow", Decimal("26.846700"), Decimal("80.946200")),
    "gujarat": ("Ahmedabad", Decimal("23.022500"), Decimal("72.571400")),
}


class WeatherServiceError(Exception):
    """Base error for weather service operations."""


class WeatherConfigError(WeatherServiceError):
    """Raised when configuration or location data is invalid."""


class WeatherTimeoutError(WeatherServiceError):
    """Raised when external API times out."""


class WeatherRateLimitError(WeatherServiceError):
    """Raised when external API returns HTTP 429 Rate Limit."""


def _get_api_config():
    """Returns validated API config from settings."""
    api_key = getattr(settings, "WEATHER_API_KEY", "")
    base_url = getattr(settings, "WEATHER_API_URL", "https://api.openweathermap.org/data/2.5")
    timeout = getattr(settings, "WEATHER_API_TIMEOUT_SECONDS", 8)
    cache_ttl = getattr(settings, "WEATHER_CACHE_TTL_SECONDS", 1800)
    return api_key, base_url, timeout, cache_ttl


def _map_wmo_code(code):
    """Maps WMO weather interpretation codes from Open-Meteo to (condition, description)."""
    try:
        code = int(code)
    except (TypeError, ValueError):
        return "Clear", "clear sky"

    if code == 0:
        return "Clear", "clear sky"
    if code in (1, 2):
        return "Clouds", "partly cloudy"
    if code == 3:
        return "Clouds", "overcast sky"
    if code in (45, 48):
        return "Mist", "fog / mist"
    if code in (51, 53, 55, 56, 57):
        return "Drizzle", "light to moderate drizzle"
    if code in (61, 63, 65, 66, 67, 80, 81, 82):
        return "Rain", "rain showers"
    if code in (71, 73, 75, 77, 85, 86):
        return "Snow", "snowfall"
    if code in (95, 96, 99):
        return "Thunderstorm", "thunderstorm"
    return "Clear", "clear sky"


def geocode_location(place_name, state="", timeout=8):
    """
    Resolves an Indian village/town/district/pincode or 'lat, lon' into
    (resolved_label, lat, lon) using Open-Meteo Geocoding.
    Prefers country_code='IN' and matching state (`admin1`) to avoid ambiguous foreign city names.
    """
    query = (place_name or "").strip()
    state_clean = (state or "").strip()

    # Support direct "lat, lon" input
    if "," in query:
        parts = [p.strip() for p in query.split(",")]
        if len(parts) == 2:
            try:
                lat_v = float(parts[0])
                lon_v = float(parts[1])
                if -90 <= lat_v <= 90 and -180 <= lon_v <= 180:
                    lat = Decimal(str(round(lat_v, 6)))
                    lon = Decimal(str(round(lon_v, 6)))
                    return f"GPS ({lat}, {lon})", lat, lon
            except ValueError:
                pass

    if not query and state_clean:
        cap = STATE_CAPITAL_FALLBACKS.get(state_clean.lower())
        if cap:
            return f"{cap[0]}, {state_clean}", cap[1], cap[2]
        query = state_clean

    if not query:
        return None, None, None

    cache_key = f"geocode_in_{query.lower().replace(' ', '_')}_{state_clean.lower().replace(' ', '_')}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    try:
        resp = requests.get(
            OPEN_METEO_GEOCODE_URL,
            params={"name": query, "count": 8, "language": "en", "format": "json"},
            timeout=timeout,
        )
        if resp.status_code == 200:
            results = resp.json().get("results") or []
            in_results = [r for r in results if r.get("country_code") == "IN"] or results
            chosen = None
            if state_clean:
                for r in in_results:
                    if state_clean.lower() in (r.get("admin1") or "").lower():
                        chosen = r
                        break
            if chosen is None and in_results:
                chosen = in_results[0]

            if chosen and chosen.get("latitude") is not None and chosen.get("longitude") is not None:
                lat = Decimal(str(round(float(chosen["latitude"]), 6)))
                lon = Decimal(str(round(float(chosen["longitude"]), 6)))
                label = ", ".join(p for p in [chosen.get("name"), chosen.get("admin1")] if p)
                result = (label, lat, lon)
                cache.set(cache_key, result, 86400)
                return result
    except requests.exceptions.RequestException as exc:
        logger.warning("Geocoding failed for '%s': %s", query, exc)

    if state_clean:
        cap = STATE_CAPITAL_FALLBACKS.get(state_clean.lower())
        if cap:
            return f"{cap[0]}, {state_clean}", cap[1], cap[2]
    return None, None, None


def resolve_farm_coordinates(farm, timeout=8):
    """Returns (lat, lon) for a farm, auto-geocoding district/state if coordinates are unset."""
    if farm.latitude is not None and farm.longitude is not None:
        return farm.latitude, farm.longitude

    place = (farm.district or farm.village or getattr(farm.farmer, "district", "") or "").strip()
    state = (farm.state or getattr(farm.farmer, "state", "") or "Tamil Nadu").strip()

    _, lat, lon = geocode_location(place, state=state, timeout=timeout)
    if lat is not None and lon is not None:
        farm.latitude = lat
        farm.longitude = lon
        farm.save(update_fields=["latitude", "longitude"])
        return lat, lon
    return None, None


def fetch_live_weather_by_coords(lat, lon, timeout=8):
    """
    Fetches real-time current weather & 5-day daily forecast from Open-Meteo (no API key required).
    Returns (current_dict, daily_list, raw_json).
    """
    resp = requests.get(
        OPEN_METEO_FORECAST_URL,
        params={
            "latitude": str(lat),
            "longitude": str(lon),
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,rain,weather_code,wind_speed_10m",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,relative_humidity_2m_mean",
            "timezone": "auto",
            "forecast_days": 5,
        },
        timeout=timeout,
    )
    if resp.status_code == 429:
        raise WeatherRateLimitError("Weather API rate limit reached (HTTP 429). Please try again later.")
    resp.raise_for_status()
    data = resp.json()

    cur = data.get("current") or {}
    cond, desc = _map_wmo_code(cur.get("weather_code"))
    current_parsed = {
        "temperature_celsius": Decimal(str(round(float(cur.get("temperature_2m", 0)), 2))),
        "feels_like_celsius": Decimal(str(round(float(cur.get("apparent_temperature", cur.get("temperature_2m", 0))), 2))),
        "humidity_percent": Decimal(str(round(float(cur.get("relative_humidity_2m", 0)), 2))),
        "rainfall_mm": Decimal(str(round(float(cur.get("rain", 0) or 0), 2))),
        "wind_speed_kmph": Decimal(str(round(float(cur.get("wind_speed_10m", 0) or 0), 2))),
        "condition": cond,
        "condition_description": desc,
        "observed_time": cur.get("time", ""),
    }

    daily = data.get("daily") or {}
    dates = daily.get("time") or []
    t_maxs = daily.get("temperature_2m_max") or []
    t_mins = daily.get("temperature_2m_min") or []
    rains = daily.get("precipitation_sum") or []
    hums = daily.get("relative_humidity_2m_mean") or []
    codes = daily.get("weather_code") or []

    daily_parsed = []
    for idx, d_str in enumerate(dates[:5]):
        f_date = datetime.strptime(d_str, "%Y-%m-%d").date()
        fc_cond, _ = _map_wmo_code(codes[idx] if idx < len(codes) else 0)
        daily_parsed.append({
            "forecast_date": f_date,
            "temp_min_celsius": Decimal(str(round(float(t_mins[idx]), 2))) if idx < len(t_mins) else Decimal("0"),
            "temp_max_celsius": Decimal(str(round(float(t_maxs[idx]), 2))) if idx < len(t_maxs) else Decimal("0"),
            "humidity_percent": Decimal(str(round(float(hums[idx]), 2))) if idx < len(hums) and hums[idx] is not None else Decimal("0"),
            "rainfall_expected_mm": Decimal(str(round(float(rains[idx] or 0), 2))) if idx < len(rains) else Decimal("0"),
            "condition": fc_cond,
        })

    return current_parsed, daily_parsed, data


def fetch_place_weather_snapshot(place_name, state="Tamil Nadu", fallback_district=""):
    """
    Fetches cached live weather snapshot (current + 5-day forecast) for a village/town/pincode/district/GPS.
    Used by the Quick Location Weather Lookup on /weather/.
    """
    _, _, timeout, cache_ttl = _get_api_config()
    label, lat, lon = geocode_location(place_name, state=state, timeout=timeout)
    if (lat is None or lon is None) and fallback_district and fallback_district != place_name:
        label, lat, lon = geocode_location(fallback_district, state=state, timeout=timeout)
    if lat is None or lon is None:
        return None, f"Could not locate '{place_name or fallback_district}'."

    cache_key = f"weather_place_{lat}_{lon}"
    cached = cache.get(cache_key)
    if cached:
        return cached, None

    try:
        current_parsed, daily_parsed, _ = fetch_live_weather_by_coords(lat, lon, timeout=timeout)
        snapshot = {
            "location": label or place_name,
            "latitude": lat,
            "longitude": lon,
            "current": current_parsed,
            "daily": daily_parsed,
            "source": "Open-Meteo Live Weather",
        }
        cache.set(cache_key, snapshot, cache_ttl)
        return snapshot, None
    except requests.exceptions.RequestException as exc:
        return None, f"Live weather lookup unavailable ({exc})."


def fetch_current_weather(farm, force_refresh=False):
    """
    Fetch live weather observation for a farm.
    Uses OpenWeatherMap if WEATHER_API_KEY is set, otherwise uses Open-Meteo real-time API.
    """
    api_key, base_url, timeout, cache_ttl = _get_api_config()
    cache_key = f"weather_current_farm_{farm.pk}"

    if not force_refresh:
        cached_record_id = cache.get(cache_key)
        if cached_record_id:
            try:
                record = WeatherRecord.objects.get(pk=cached_record_id)
                return record, True, None
            except WeatherRecord.DoesNotExist:
                pass

    lat, lon = resolve_farm_coordinates(farm, timeout=timeout)
    if lat is None or lon is None:
        err = f"Farm '{farm.name}' has no district or GPS coordinates set."
        fallback = WeatherRecord.objects.filter(farm=farm).first()
        return fallback, False, err

    try:
        if api_key:
            url = f"{base_url}/weather"
            params = {"lat": str(lat), "lon": str(lon), "appid": api_key, "units": "metric"}
            response = requests.get(url, params=params, timeout=timeout)
            if response.status_code == 429:
                raise WeatherRateLimitError("Weather API rate limit reached (HTTP 429). Please try again later.")
            response.raise_for_status()
            data = response.json()

            temp = Decimal(str(round(data["main"]["temp"], 2)))
            feels_like = Decimal(str(round(data["main"].get("feels_like", data["main"]["temp"]), 2)))
            humidity = Decimal(str(data["main"]["humidity"]))
            rain = Decimal(str(data.get("rain", {}).get("1h", 0)))
            wind_kmph = Decimal(str(round(data.get("wind", {}).get("speed", 0) * 3.6, 2)))
            condition = data.get("weather", [{}])[0].get("main", "Clear")
            description = data.get("weather", [{}])[0].get("description", "")
        else:
            current_parsed, _, data = fetch_live_weather_by_coords(lat, lon, timeout=timeout)
            temp = current_parsed["temperature_celsius"]
            feels_like = current_parsed["feels_like_celsius"]
            humidity = current_parsed["humidity_percent"]
            rain = current_parsed["rainfall_mm"]
            wind_kmph = current_parsed["wind_speed_kmph"]
            condition = current_parsed["condition"]
            description = current_parsed["condition_description"]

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
        cache.set(cache_key, record.pk, cache_ttl)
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
    Uses OpenWeatherMap if WEATHER_API_KEY is set, otherwise uses Open-Meteo real-time API.
    """
    api_key, base_url, timeout, cache_ttl = _get_api_config()
    cache_key = f"weather_forecast_farm_{farm.pk}"

    if not force_refresh and cache.get(cache_key):
        cached_forecasts = list(
            WeatherForecast.objects.filter(farm=farm, forecast_date__gte=date.today())[:5]
        )
        if cached_forecasts:
            return cached_forecasts, True, None

    lat, lon = resolve_farm_coordinates(farm, timeout=timeout)
    if lat is None or lon is None:
        fallback = list(WeatherForecast.objects.filter(farm=farm, forecast_date__gte=date.today())[:5])
        return fallback, False, "Farm coordinates missing. Forecast unavailable."

    try:
        forecasts = []
        if api_key:
            url = f"{base_url}/forecast"
            params = {"lat": str(lat), "lon": str(lon), "appid": api_key, "units": "metric"}
            response = requests.get(url, params=params, timeout=timeout)
            if response.status_code == 429:
                raise WeatherRateLimitError("Weather API rate limit reached.")
            response.raise_for_status()
            data = response.json()

            daily_groups = {}
            for entry in data.get("list", []):
                dt_txt = entry.get("dt_txt", "")
                if not dt_txt:
                    continue
                entry_date = datetime.strptime(dt_txt, "%Y-%m-%d %H:%M:%S").date()
                daily_groups.setdefault(entry_date, []).append(entry)

            for f_date, entries in sorted(daily_groups.items())[:5]:
                temps = [e["main"]["temp"] for e in entries]
                humidities = [e["main"]["humidity"] for e in entries]
                rains = [e.get("rain", {}).get("3h", 0) for e in entries]
                conditions = [e["weather"][0]["main"] for e in entries if e.get("weather")]

                forecast_obj, _ = WeatherForecast.objects.update_or_create(
                    farm=farm,
                    forecast_date=f_date,
                    defaults={
                        "temp_min_celsius": Decimal(str(round(min(temps), 2))),
                        "temp_max_celsius": Decimal(str(round(max(temps), 2))),
                        "humidity_percent": Decimal(str(round(sum(humidities) / len(humidities), 2))),
                        "rainfall_expected_mm": Decimal(str(round(sum(rains), 2))),
                        "condition": max(set(conditions), key=conditions.count) if conditions else "Clear",
                    },
                )
                forecasts.append(forecast_obj)
        else:
            _, daily_parsed, _ = fetch_live_weather_by_coords(lat, lon, timeout=timeout)
            for item in daily_parsed:
                forecast_obj, _ = WeatherForecast.objects.update_or_create(
                    farm=farm,
                    forecast_date=item["forecast_date"],
                    defaults={
                        "temp_min_celsius": item["temp_min_celsius"],
                        "temp_max_celsius": item["temp_max_celsius"],
                        "humidity_percent": item["humidity_percent"],
                        "rainfall_expected_mm": item["rainfall_expected_mm"],
                        "condition": item["condition"],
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

    if record.temperature_celsius and record.temperature_celsius >= Decimal("40.0"):
        title = f"Extreme Heat Warning ({record.temperature_celsius}°C)"
        desc = (
            f"Temperature at {record.farm.name} reached {record.temperature_celsius}°C. "
            f"Protect crops with timely mulching and evening irrigation."
        )
        WeatherAlert.objects.create(farm=record.farm, title=title, description=desc, severity="severe")
        notify(record.farm.farmer, "weather", title, desc, severity="critical")

    if record.rainfall_mm and record.rainfall_mm >= Decimal("40.0"):
        title = f"Heavy Rainfall Warning ({record.rainfall_mm}mm)"
        desc = (
            f"{record.rainfall_mm}mm rainfall recorded at {record.farm.name}. "
            f"Check field drainage to prevent waterlogging and root rot."
        )
        WeatherAlert.objects.create(farm=record.farm, title=title, description=desc, severity="high")
        notify(record.farm.farmer, "weather", title, desc, severity="critical")

    if record.wind_speed_kmph and record.wind_speed_kmph >= Decimal("45.0"):
        title = f"High Wind Warning ({record.wind_speed_kmph} km/h)"
        desc = (
            f"Strong winds of {record.wind_speed_kmph} km/h recorded at {record.farm.name}. "
            f"Stake tall crops (banana, sugarcane, maize) and suspend spray applications."
        )
        WeatherAlert.objects.create(farm=record.farm, title=title, description=desc, severity="medium")
        notify(record.farm.farmer, "weather", title, desc, severity="warning")


def get_smart_irrigation_advisory(farm, crop_cycle=None):
    """Generates smart weather-linked irrigation guidance for a farm."""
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
