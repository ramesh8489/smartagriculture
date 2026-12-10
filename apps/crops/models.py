from datetime import date, timedelta
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.db import models
from apps.farmers.models import Farmer, Farm


class Crop(models.Model):
    """Master catalog of crop types (shared reference data)."""

    CATEGORY_CHOICES = [
        ("cereal", "Cereal"), ("pulse", "Pulse"), ("vegetable", "Vegetable"),
        ("fruit", "Fruit"), ("cash_crop", "Cash Crop"), ("spice", "Spice"), ("other", "Other"),
    ]

    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="other")
    season = models.CharField(max_length=50, help_text="e.g. Kharif, Rabi, Zaid", blank=True)
    average_duration_days = models.PositiveIntegerField(help_text="Typical days from sowing to harvest")
    ideal_soil = models.CharField(max_length=100, blank=True)
    water_requirement_mm = models.PositiveIntegerField(help_text="Approx total water need in mm", default=0)
    image = models.ImageField(upload_to="crop_images/", blank=True, null=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class CropCycle(models.Model):
    """One planting cycle of a crop on a specific farm — planning, tracking, and history."""

    STATUS_CHOICES = [
        ("planned", "Planned"),
        ("sown", "Sown"),
        ("growing", "Growing"),
        ("harvested", "Harvested"),
        ("failed", "Failed"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="crop_cycles")
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="crop_cycles")
    crop = models.ForeignKey(Crop, on_delete=models.PROTECT, related_name="cycles")
    area_planted_acres = models.DecimalField(max_digits=8, decimal_places=2)
    planned_sowing_date = models.DateField()
    actual_sowing_date = models.DateField(blank=True, null=True)
    expected_harvest_date = models.DateField(blank=True, null=True)
    actual_harvest_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="planned")
    yield_quantity_kg = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-planned_sowing_date"]

    def __str__(self):
        return f"{self.crop.name} @ {self.farm.name} ({self.status})"

    def clean(self):
        super().clean()
        errors = {}

        # 1. Acreage validation: cannot plant more area than the farm possesses
        if self.farm_id and self.area_planted_acres is not None:
            if self.area_planted_acres <= Decimal("0"):
                errors["area_planted_acres"] = "Planted area must be greater than 0 acres."
            elif self.area_planted_acres > self.farm.area_in_acres:
                errors["area_planted_acres"] = (
                    f"Planted area ({self.area_planted_acres} acres) cannot exceed "
                    f"total farm area ({self.farm.area_in_acres} acres)."
                )

        # 2. Planned sowing vs Expected harvest
        if self.planned_sowing_date and self.expected_harvest_date:
            if self.expected_harvest_date < self.planned_sowing_date:
                errors["expected_harvest_date"] = "Expected harvest date cannot be earlier than planned sowing date."

        # 3. Actual sowing vs Actual harvest
        if self.actual_sowing_date and self.actual_harvest_date:
            if self.actual_harvest_date < self.actual_sowing_date:
                errors["actual_harvest_date"] = "Actual harvest date cannot be earlier than actual sowing date."

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        # Auto-compute expected_harvest_date from crop duration if not provided
        if not self.expected_harvest_date and self.planned_sowing_date and self.crop_id:
            duration = self.crop.average_duration_days or 90
            self.expected_harvest_date = self.planned_sowing_date + timedelta(days=duration)

        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def duration_days(self):
        if self.actual_sowing_date and self.actual_harvest_date:
            return (self.actual_harvest_date - self.actual_sowing_date).days
        return None

    @property
    def is_active(self):
        return self.status in ["planned", "sown", "growing"]

    @property
    def effective_sowing_date(self):
        return self.actual_sowing_date or self.planned_sowing_date

    @property
    def days_in_field(self):
        sow = self.effective_sowing_date
        if not sow:
            return 0
        end = self.actual_harvest_date or date.today()
        diff = (end - sow).days
        return max(0, diff)

    @property
    def days_until_harvest(self):
        if self.actual_harvest_date or self.status == "harvested":
            return 0
        if not self.expected_harvest_date:
            return None
        return (self.expected_harvest_date - date.today()).days

    @property
    def progress_percentage(self):
        if self.status == "harvested":
            return 100
        if self.status == "planned":
            return 10
        total_days = self.crop.average_duration_days or 90
        current = self.days_in_field
        pct = int((current / total_days) * 100) if total_days else 0
        return min(max(pct, 15), 95)


class CropGrowthStage(models.Model):
    """Tracks distinct physiological development stages for a crop cycle."""

    DEFAULT_STAGES = [
        ("Land Prep & Sowing", 14),
        ("Germination & Vegetative", 30),
        ("Flowering & Tillering", 25),
        ("Fruit / Grain Formation", 25),
        ("Ripening & Harvesting", 15),
    ]

    crop_cycle = models.ForeignKey(CropCycle, on_delete=models.CASCADE, related_name="growth_stages")
    stage_name = models.CharField(max_length=150)
    stage_order = models.PositiveIntegerField(default=1)
    start_date = models.DateField(blank=True, null=True)
    estimated_end_date = models.DateField(blank=True, null=True)
    actual_end_date = models.DateField(blank=True, null=True)
    is_completed = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["stage_order", "start_date"]

    def __str__(self):
        return f"{self.crop_cycle} - Stage {self.stage_order}: {self.stage_name}"


class CultivationTask(models.Model):
    """Actionable field tasks, agronomic jobs, and upcoming reminders."""

    TASK_TYPE_CHOICES = [
        ("land_prep", "Land Preparation & Tillage"),
        ("sowing", "Sowing & Transplanting"),
        ("weeding", "Weeding & Hoeing"),
        ("irrigation", "Irrigation Check"),
        ("fertilizer", "Fertilizer Application"),
        ("pesticide", "Pesticide / Spray"),
        ("pruning", "Pruning & Thinning"),
        ("harvesting", "Harvesting"),
        ("other", "General Cultivation"),
    ]

    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]

    crop_cycle = models.ForeignKey(CropCycle, on_delete=models.CASCADE, related_name="cultivation_tasks")
    title = models.CharField(max_length=200)
    task_type = models.CharField(max_length=20, choices=TASK_TYPE_CHOICES, default="other")
    due_date = models.DateField()
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default="medium")
    is_completed = models.BooleanField(default=False)
    completed_date = models.DateField(blank=True, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["is_completed", "due_date", "-priority"]

    def __str__(self):
        return f"[{self.get_task_type_display()}] {self.title} (Due: {self.due_date})"

    @property
    def is_overdue(self):
        return not self.is_completed and self.due_date < date.today()

    @property
    def days_remaining(self):
        return (self.due_date - date.today()).days


class CropInputApplication(models.Model):
    """Historical record of fertilizers, manures, and pesticide sprays applied."""

    APPLICATION_TYPE_CHOICES = [
        ("fertilizer", "Chemical Fertilizer"),
        ("pesticide", "Pesticide / Insecticide / Fungicide"),
        ("manure", "Organic Manure / Compost"),
        ("bio_fertilizer", "Bio-fertilizer"),
        ("growth_regulator", "Plant Growth Regulator"),
        ("other", "Other Input"),
    ]

    crop_cycle = models.ForeignKey(CropCycle, on_delete=models.CASCADE, related_name="input_applications")
    application_type = models.CharField(max_length=20, choices=APPLICATION_TYPE_CHOICES, default="fertilizer")
    product_name = models.CharField(max_length=150, help_text="e.g. Urea, NPK 19-19-19, Neem Oil, Mancozeb")
    dosage_per_acre = models.CharField(max_length=50, blank=True, help_text="e.g. 50 kg/acre or 2.5 ml/L")
    total_quantity = models.DecimalField(max_digits=10, decimal_places=2, help_text="Total quantity applied")
    unit = models.CharField(max_length=20, default="kg", help_text="e.g. kg, L, grams, ml, bags")
    application_date = models.DateField()
    target_purpose = models.CharField(max_length=200, blank=True, help_text="e.g. Basal dose, Aphid control, Vegetative boost")
    cost = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Total cost in ₹")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-application_date"]

    def __str__(self):
        return f"{self.product_name} ({self.total_quantity} {self.unit}) on {self.crop_cycle} - {self.application_date}"


def create_default_growth_stages(crop_cycle):
    """Helper to populate standard growth stages when a crop cycle begins."""
    sow_date = crop_cycle.effective_sowing_date
    current_date = sow_date
    stages = []

    # Pro-rate durations based on crop's average_duration_days
    total_duration = crop_cycle.crop.average_duration_days or 90
    proportions = [0.15, 0.30, 0.25, 0.20, 0.10]
    stage_titles = [
        "Land Preparation & Sowing",
        "Germination & Vegetative Growth",
        "Flowering & Tillering",
        "Fruit / Grain Development",
        "Maturity & Harvest",
    ]

    for order, (title, prop) in enumerate(zip(stage_titles, proportions), start=1):
        days = max(5, int(total_duration * prop))
        end_date = current_date + timedelta(days=days)
        stage = CropGrowthStage(
            crop_cycle=crop_cycle,
            stage_name=title,
            stage_order=order,
            start_date=current_date,
            estimated_end_date=end_date,
            is_completed=(order == 1 if crop_cycle.status in ["sown", "growing"] else False),
        )
        stages.append(stage)
        current_date = end_date

    CropGrowthStage.objects.bulk_create(stages)
    return stages
