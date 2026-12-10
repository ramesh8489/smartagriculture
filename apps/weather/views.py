from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse
from django.views.generic import ListView, View

from apps.farmers.models import Farm
from .models import WeatherRecord, WeatherAlert, WeatherForecast
from .services import fetch_current_weather, fetch_forecast, get_smart_irrigation_advisory


class WeatherListView(LoginRequiredMixin, ListView):
    """Farm-by-farm weather overview: live observations, 5-day forecast, and irrigation advisory."""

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

        # Build farm-specific weather snapshots with forecasts and smart advisories
        farm_weather_data = []
        for farm in farms:
            latest_record = WeatherRecord.objects.filter(farm=farm).first()
            forecasts = list(WeatherForecast.objects.filter(farm=farm).order_by("forecast_date")[:5])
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
        ctx["alerts"] = WeatherAlert.objects.filter(farm__farmer=farmer, is_read=False).order_by("-issued_at")
        return ctx


class WeatherRefreshView(LoginRequiredMixin, View):
    """POST endpoint to request a live refresh of observations & forecasts for a farm."""

    def post(self, request, *args, **kwargs):
        farm = get_object_or_404(Farm, pk=kwargs["farm_id"], farmer=request.user)

        record, is_live, err = fetch_current_weather(farm, force_refresh=True)
        _, fc_live, fc_err = fetch_forecast(farm, force_refresh=True)

        if is_live:
            messages.success(request, f"Weather observation & 5-day forecast refreshed for {farm.name}.")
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
