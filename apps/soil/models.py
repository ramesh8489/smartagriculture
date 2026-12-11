from django.db import models
from apps.farmers.models import Farmer, Farm
from apps.crops.models import Crop


class SoilTestReport(models.Model):
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="soil_reports")
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="soil_reports")
    target_crop = models.ForeignKey(Crop, on_delete=models.SET_NULL, null=True, blank=True, related_name="soil_reports")
    sample_date = models.DateField()
    lab_name = models.CharField(max_length=150, default="District Soil Testing Lab")
    ph_level = models.DecimalField(max_digits=4, decimal_places=2, help_text="Optimal range: 6.0 - 7.5")
    nitrogen_kg_ha = models.DecimalField(max_digits=7, decimal_places=2, help_text="Available N (kg/ha)")
    phosphorus_kg_ha = models.DecimalField(max_digits=7, decimal_places=2, help_text="Available P (kg/ha)")
    potassium_kg_ha = models.DecimalField(max_digits=7, decimal_places=2, help_text="Available K (kg/ha)")
    organic_carbon_pct = models.DecimalField(max_digits=4, decimal_places=2, default=0.55)
    ec_ds_m = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Salinity (dS/m)")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-sample_date", "-created_at"]

    def __str__(self):
        return f"{self.farm.name} Soil Report ({self.sample_date})"
