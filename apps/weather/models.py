from datetime import timedelta
from django.db import models
from django.utils import timezone
from apps.farmers.models import Farm


class WeatherRecord(models.Model):
    """A real-time snapshot of weather for a farm's location, fetched from the weather API."""

    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="weather_records")
    recorded_at = models.DateTimeField(auto_now_add=True)
    temperature_celsius = models.DecimalField(max_digits=5, decimal_places=2)
    feels_like_celsius = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    humidity_percent = models.DecimalField(max_digits=5, decimal_places=2)
    rainfall_mm = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    wind_speed_kmph = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    condition = models.CharField(max_length=100, blank=True, help_text="e.g. Clear, Clouds, Rain, Thunderstorm")
    condition_description = models.CharField(max_length=150, blank=True, help_text="e.g. light rain, scattered clouds")
    raw_api_response = models.JSONField(blank=True, null=True)

    class Meta:
        ordering = ["-recorded_at"]

    def __str__(self):
        return f"{self.farm.name} @ {self.recorded_at:%Y-%m-%d %H:%M} - {self.temperature_celsius}°C"

    @property
    def is_stale(self):
        """Returns True if the record is older than 2 hours."""
        return (timezone.now() - self.recorded_at) > timedelta(hours=2)

    @property
    def age_humanized(self):
        diff = timezone.now() - self.recorded_at
        minutes = int(diff.total_seconds() / 60)
        if minutes < 60:
            return f"{minutes}m ago"
        hours = int(minutes / 60)
        if hours < 24:
            return f"{hours}h ago"
        return f"{diff.days}d ago"


class WeatherForecast(models.Model):
    """Daily forecast snapshot for a farm location."""

    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="weather_forecasts")
    forecast_date = models.DateField()
    temp_min_celsius = models.DecimalField(max_digits=5, decimal_places=2)
    temp_max_celsius = models.DecimalField(max_digits=5, decimal_places=2)
    humidity_percent = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    rainfall_expected_mm = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    condition = models.CharField(max_length=100, blank=True)
    fetched_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["forecast_date"]
        unique_together = ("farm", "forecast_date")

    def __str__(self):
        return f"{self.farm.name} on {self.forecast_date}: {self.temp_min_celsius}°C - {self.temp_max_celsius}°C ({self.condition})"


class WeatherAlert(models.Model):
    """Rule-based extreme weather warning triggered by observation thresholds."""

    SEVERITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("severe", "Severe"),
    ]

    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="weather_alerts")
    title = models.CharField(max_length=200)
    description = models.TextField()
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES, default="low")
    issued_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-issued_at"]

    def __str__(self):
        return f"[{self.severity.upper()}] {self.title} @ {self.farm.name}"
