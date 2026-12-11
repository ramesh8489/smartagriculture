from django.contrib import admin
from .models import FarmWorker, LaborLog, Equipment, EquipmentUsageLog


@admin.register(FarmWorker)
class FarmWorkerAdmin(admin.ModelAdmin):
    list_display = ("name", "farmer", "skill_type", "daily_wage", "is_active")
    list_filter = ("skill_type", "is_active")


@admin.register(LaborLog)
class LaborLogAdmin(admin.ModelAdmin):
    list_display = ("worker", "farm", "work_date", "attendance", "wage_paid")
    list_filter = ("attendance", "work_date")


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ("name", "farmer", "category", "ownership", "hourly_rate")
    list_filter = ("category", "ownership")


@admin.register(EquipmentUsageLog)
class EquipmentUsageLogAdmin(admin.ModelAdmin):
    list_display = ("equipment", "farm", "used_date", "hours_used", "rental_cost", "fuel_cost")
