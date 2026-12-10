import os
import uuid
from django.db import models
from apps.farmers.models import Farmer
from apps.crops.models import Crop, CropCycle
from .validators import validate_leaf_image


def disease_scan_upload_path(instance, filename):
    """
    Generates a secure, randomized, isolated upload path per farmer:
    disease_images/scans/farmer_<id>/<uuid>.<ext>
    """
    ext = os.path.splitext(filename)[1].lower()
    if not ext:
        ext = ".jpg"
    safe_filename = f"{uuid.uuid4().hex[:16]}{ext}"
    farmer_id = instance.farmer_id if instance.farmer_id else "general"
    return f"disease_images/scans/farmer_{farmer_id}/{safe_filename}"


class Disease(models.Model):
    """Reference database of crop diseases (used for browsing, symptoms, treatments and ML class labels)."""

    SEVERITY_CHOICES = [
        ("low", "Low"),
        ("moderate", "Moderate"),
        ("high", "High"),
        ("critical", "Critical"),
    ]

    name = models.CharField(max_length=150, unique=True)
    scientific_name = models.CharField(max_length=150, blank=True, help_text="Botanical/pathogen name")
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name="diseases")
    symptoms = models.TextField()
    causes = models.TextField(blank=True)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default="moderate")
    affected_parts = models.CharField(max_length=150, blank=True, default="Leaves", help_text="e.g. Leaves, Stems, Fruit")
    treatment = models.TextField(help_text="Standard recovery and treatment advisory")
    organic_treatment = models.TextField(blank=True, help_text="Organic/biopesticide treatment recommendations")
    chemical_treatment = models.TextField(blank=True, help_text="Chemical fungicides/bactericides with recommended dosage")
    prevention = models.TextField(blank=True, help_text="Preventive actions to protect future crops")
    reference_image = models.ImageField(upload_to="disease_images/reference/", blank=True, null=True)

    class Meta:
        ordering = ["crop__name", "name"]

    def __str__(self):
        return f"{self.name} ({self.crop.name})"

    @property
    def severity_badge_class(self):
        mapping = {
            "low": "bg-info text-dark",
            "moderate": "bg-warning text-dark",
            "high": "bg-danger",
            "critical": "bg-danger text-white",
        }
        return mapping.get(self.severity, "bg-secondary")


# Alias for backward compatibility and prompt requirement reference
DiseaseInfo = Disease


class DiseaseScan(models.Model):
    """A crop leaf inspection record with security validation, diagnosis or transparent fallback."""

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("done", "Analyzed"),
        ("unavailable", "AI Unavailable"),
        ("failed", "Failed"),
    ]

    SEVERITY_CHOICES = [
        ("unknown", "Not Assessed"),
        ("low", "Low"),
        ("moderate", "Moderate"),
        ("high", "High"),
        ("critical", "Critical"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="disease_scans")
    crop_cycle = models.ForeignKey(CropCycle, on_delete=models.SET_NULL, null=True, blank=True, related_name="scans")
    image = models.ImageField(upload_to=disease_scan_upload_path, validators=[validate_leaf_image])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default="unknown")
    predicted_disease = models.ForeignKey(
        Disease, on_delete=models.SET_NULL, null=True, blank=True, related_name="scan_predictions"
    )
    confidence_percent = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    is_healthy = models.BooleanField(default=False)
    ai_available = models.BooleanField(default=False, help_text="Whether automated AI inference was available")
    symptoms_observed = models.TextField(blank=True, help_text="Symptoms observed in the field by the farmer")
    treatment_guidance = models.TextField(blank=True, help_text="Recommended immediate actions and treatment")
    preventive_measures = models.TextField(blank=True, help_text="Proactive measures to stop spread")
    notes = models.TextField(blank=True, help_text="Follow-up notes or action log")
    raw_model_output = models.JSONField(blank=True, null=True)
    scanned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-scanned_at"]

    def __str__(self):
        if self.is_healthy:
            result = "Healthy"
        elif self.predicted_disease:
            result = self.predicted_disease.name
        elif self.status == "unavailable":
            result = "AI Unavailable"
        else:
            result = self.get_status_display()
        return f"Scan #{self.pk} - {result}"

    @property
    def severity_badge_class(self):
        mapping = {
            "unknown": "bg-secondary",
            "low": "bg-info text-dark",
            "moderate": "bg-warning text-dark",
            "high": "bg-danger",
            "critical": "bg-danger text-white",
        }
        return mapping.get(self.severity, "bg-secondary")

    @property
    def status_badge_class(self):
        mapping = {
            "pending": "bg-warning text-dark",
            "done": "bg-success",
            "unavailable": "bg-info text-dark",
            "failed": "bg-danger",
        }
        return mapping.get(self.status, "bg-secondary")
