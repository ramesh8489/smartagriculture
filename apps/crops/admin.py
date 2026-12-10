from django.contrib import admin
from .models import Crop, CropCycle, CropGrowthStage, CultivationTask, CropInputApplication


class CropGrowthStageInline(admin.TabularInline):
    model = CropGrowthStage
    extra = 0


class CultivationTaskInline(admin.TabularInline):
    model = CultivationTask
    extra = 0


class CropInputApplicationInline(admin.TabularInline):
    model = CropInputApplication
    extra = 0


@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "season", "average_duration_days", "water_requirement_mm")
    list_filter = ("category", "season")
    search_fields = ("name",)


@admin.register(CropCycle)
class CropCycleAdmin(admin.ModelAdmin):
    list_display = ("crop", "farmer", "farm", "status", "area_planted_acres", "planned_sowing_date",
                     "expected_harvest_date", "actual_harvest_date", "yield_quantity_kg")
    list_filter = ("status", "crop", "farm")
    search_fields = ("farmer__username", "farm__name", "crop__name")
    inlines = [CropGrowthStageInline, CultivationTaskInline, CropInputApplicationInline]


@admin.register(CultivationTask)
class CultivationTaskAdmin(admin.ModelAdmin):
    list_display = ("title", "crop_cycle", "task_type", "due_date", "priority", "is_completed")
    list_filter = ("task_type", "priority", "is_completed")
    search_fields = ("title", "crop_cycle__crop__name", "crop_cycle__farmer__username")


@admin.register(CropInputApplication)
class CropInputApplicationAdmin(admin.ModelAdmin):
    list_display = ("product_name", "crop_cycle", "application_type", "total_quantity", "unit", "application_date", "cost")
    list_filter = ("application_type", "application_date")
    search_fields = ("product_name", "crop_cycle__crop__name")


@admin.register(CropGrowthStage)
class CropGrowthStageAdmin(admin.ModelAdmin):
    list_display = ("stage_name", "crop_cycle", "stage_order", "start_date", "estimated_end_date", "is_completed")
    list_filter = ("is_completed", "stage_order")
