from django.contrib import admin
from .models import (
    LivestockGroup,
    AnimalRecord,
    DailyYieldLog,
    BreedingRecord,
    VaccinationSchedule,
    LivestockSale,
)


@admin.register(LivestockGroup)
class LivestockGroupAdmin(admin.ModelAdmin):
    list_display = ("name", "farmer", "animal_type", "breed", "count", "shed_location", "health_status")
    list_filter = ("animal_type", "health_status")


@admin.register(AnimalRecord)
class AnimalRecordAdmin(admin.ModelAdmin):
    list_display = ("tag_id", "nickname", "group", "gender", "purpose", "weight_kg", "status")
    list_filter = ("status", "purpose", "gender")
    search_fields = ("tag_id", "nickname", "group__name")


@admin.register(DailyYieldLog)
class DailyYieldLogAdmin(admin.ModelAdmin):
    list_display = ("group", "animal", "log_date", "yield_type", "quantity", "feed_cost", "revenue_amount")
    list_filter = ("yield_type", "log_date")


@admin.register(BreedingRecord)
class BreedingRecordAdmin(admin.ModelAdmin):
    list_display = ("group", "animal", "event_type", "service_date", "expected_delivery_date", "offspring_count", "status")
    list_filter = ("event_type", "status")


@admin.register(VaccinationSchedule)
class VaccinationScheduleAdmin(admin.ModelAdmin):
    list_display = ("vaccine_name", "record_kind", "group", "next_due_date", "is_completed", "cost")
    list_filter = ("record_kind", "is_completed", "next_due_date")


@admin.register(LivestockSale)
class LivestockSaleAdmin(admin.ModelAdmin):
    list_display = ("group", "sale_category", "buyer_name", "sale_date", "quantity", "total_amount", "payment_status")
    list_filter = ("sale_category", "payment_status", "sale_date")
