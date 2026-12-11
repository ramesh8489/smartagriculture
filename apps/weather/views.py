from datetime import date
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse
from django.views.generic import ListView, View

from apps.farmers.models import Farm
from .models import WeatherRecord, WeatherAlert, WeatherForecast
from .services import (
    fetch_current_weather,
    fetch_forecast,
    fetch_place_weather_snapshot,
    get_smart_irrigation_advisory,
)


class WeatherListView(LoginRequiredMixin, ListView):
    """Farm-by-farm weather overview + live district lookup, 5-day forecast, and irrigation advisory."""

    model = WeatherRecord
    template_name = "weather/weather_list.html"
    context_object_name = "records"
    paginate_by = 15

    def get_queryset(self):
        return WeatherRecord.objects.filter(farm__farmer=self.request.user).select_related("farm")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        farmer = self.request.user
        farms = Farm.objects.filter(farmer=farmer)

        # Quick district lookup (defaults to farmer's district or Chennai)
        city_query = self.request.GET.get("city", "").strip()
        lookup_city = city_query or (farmer.district or "Chennai")
        lookup_state = farmer.state or "Tamil Nadu"
        quick_weather, quick_error = fetch_place_weather_snapshot(lookup_city, state=lookup_state)

        farm_weather_data = []
        for farm in farms:
            latest_record = WeatherRecord.objects.filter(farm=farm).first()
            forecasts = list(WeatherForecast.objects.filter(farm=farm, forecast_date__gte=date.today()).order_by("forecast_date")[:5])

            # Auto-sync live weather once when farm has no recent observation
            if latest_record is None or latest_record.is_stale:
                refreshed, is_live, _ = fetch_current_weather(farm, force_refresh=False)
                if refreshed:
                    latest_record = refreshed
            if not forecasts:
                fc_list, _, _ = fetch_forecast(farm, force_refresh=False)
                if fc_list:
                    forecasts = fc_list

            advisory = get_smart_irrigation_advisory(farm)
            farm_weather_data.append({
                "farm": farm,
                "latest": latest_record,
                "forecasts": forecasts,
                "advisory": advisory,
                "has_coordinates": bool(farm.latitude and farm.longitude),
            })

        ctx["farm_weather_data"] = farm_weather_data
        ctx["farms"] = farms
        ctx["quick_weather"] = quick_weather
        ctx["quick_error"] = quick_error
        ctx["city_query"] = city_query or lookup_city
        ctx["alerts"] = WeatherAlert.objects.filter(farm__farmer=farmer, is_read=False).order_by("-issued_at")
        return ctx


class WeatherRefreshView(LoginRequiredMixin, View):
    """POST endpoint to request a live refresh of observations & forecasts for a farm."""

    def post(self, request, *args, **kwargs):
        farm = get_object_or_404(Farm, pk=kwargs["farm_id"], farmer=request.user)

        record, is_live, err = fetch_current_weather(farm, force_refresh=True)
        _, fc_live, fc_err = fetch_forecast(farm, force_refresh=True)

        if is_live:
            messages.success(request, f"Live weather & 5-day forecast refreshed for {farm.name}.")
        else:
            messages.warning(request, f"Notice for {farm.name}: {err or fc_err or 'Live API unavailable.'}")

        return redirect(reverse("weather:list"))


class WeatherAlertDismissView(LoginRequiredMixin, View):
    """Dismiss / mark a weather alert as read."""

    def post(self, request, alert_id):
        alert = get_object_or_404(WeatherAlert, pk=alert_id, farm__farmer=request.user)
        alert.is_read = True
        alert.save()
        messages.success(request, "Weather alert marked as acknowledged.")
        return redirect(reverse("weather:list"))
