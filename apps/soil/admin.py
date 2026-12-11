from django.contrib import admin
from .models import SoilTestReport


@admin.register(SoilTestReport)
class SoilTestReportAdmin(admin.ModelAdmin):
    list_display = ("farm", "farmer", "target_crop", "sample_date", "ph_level", "nitrogen_kg_ha", "phosphorus_kg_ha", "potassium_kg_ha")
    list_filter = ("sample_date", "target_crop")
    search_fields = ("farm__name", "farmer__username", "lab_name")
