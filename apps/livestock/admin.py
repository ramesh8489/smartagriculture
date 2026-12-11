from django.contrib import admin
from .models import LivestockGroup, DailyYieldLog, VaccinationSchedule


@admin.register(LivestockGroup)
class LivestockGroupAdmin(admin.ModelAdmin):
    list_display = ("name", "farmer", "animal_type", "breed", "count", "health_status")
    list_filter = ("animal_type", "health_status")


@admin.register(DailyYieldLog)
class DailyYieldLogAdmin(admin.ModelAdmin):
    list_display = ("group", "log_date", "yield_type", "quantity", "revenue_amount", "feed_cost")
    list_filter = ("yield_type", "log_date")


@admin.register(VaccinationSchedule)
class VaccinationScheduleAdmin(admin.ModelAdmin):
    list_display = ("vaccine_name", "group", "next_due_date", "is_completed", "cost")
    list_filter = ("is_completed", "next_due_date")
