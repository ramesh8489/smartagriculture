from django.contrib import admin
from .models import IrrigationSchedule, IrrigationLog


class IrrigationLogInline(admin.TabularInline):
    model = IrrigationLog
    extra = 0


@admin.register(IrrigationSchedule)
class IrrigationScheduleAdmin(admin.ModelAdmin):
    list_display = ("crop_cycle", "method", "frequency_days", "next_scheduled_date", "is_active")
    list_filter = ("method", "is_active")
    inlines = [IrrigationLogInline]


@admin.register(IrrigationLog)
class IrrigationLogAdmin(admin.ModelAdmin):
    list_display = ("schedule", "irrigated_on", "water_used_liters", "duration_minutes")
