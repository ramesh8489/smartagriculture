from django.contrib import admin
from .models import Disease, DiseaseScan


@admin.register(Disease)
class DiseaseAdmin(admin.ModelAdmin):
    list_display = ("name", "crop", "severity", "scientific_name", "affected_parts")
    list_filter = ("crop", "severity")
    search_fields = ("name", "scientific_name", "symptoms", "causes", "crop__name")
    fieldsets = (
        ("Basic Information", {"fields": ("name", "scientific_name", "crop", "severity", "affected_parts")}),
        ("Pathology & Signs", {"fields": ("symptoms", "causes", "reference_image")}),
        ("Treatment Guidelines", {"fields": ("treatment", "organic_treatment", "chemical_treatment", "prevention")}),
    )


@admin.register(DiseaseScan)
class DiseaseScanAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "farmer",
        "crop_cycle",
        "status",
        "severity",
        "predicted_disease",
        "confidence_percent",
        "is_healthy",
        "ai_available",
        "scanned_at",
    )
    list_filter = ("status", "severity", "is_healthy", "ai_available", "scanned_at")
    search_fields = ("farmer__username", "predicted_disease__name", "symptoms_observed")
    readonly_fields = ("scanned_at", "raw_model_output")
