from django.contrib import admin
from .models import WeatherRecord, WeatherAlert


@admin.register(WeatherRecord)
class WeatherRecordAdmin(admin.ModelAdmin):
    list_display = ("farm", "recorded_at", "temperature_celsius", "humidity_percent", "rainfall_mm", "condition")
    list_filter = ("condition",)
    search_fields = ("farm__name",)


@admin.register(WeatherAlert)
class WeatherAlertAdmin(admin.ModelAdmin):
    list_display = ("title", "farm", "severity", "issued_at", "is_read")
    list_filter = ("severity", "is_read")
