from decimal import Decimal
from django.db import models
from apps.farmers.models import Farmer, Farm


class FarmWorker(models.Model):
    SKILL_CHOICES = [
        ("general", "General Field Work"),
        ("sowing", "Sowing & Transplanting"),
        ("spraying", "Spraying & Crop Care"),
        ("harvest", "Harvesting & Grading"),
        ("operator", "Tractor / Machinery Operator"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="workers")
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=15, blank=True)
    skill_type = models.CharField(max_length=30, choices=SKILL_CHOICES, default="general")
    daily_wage = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("500.00"))
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.get_skill_type_display()})"


class LaborLog(models.Model):
    ATTENDANCE_CHOICES = [
        ("full_day", "Full Day"),
        ("half_day", "Half Day"),
        ("absent", "Absent"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="labor_logs")
    worker = models.ForeignKey(FarmWorker, on_delete=models.CASCADE, related_name="logs")
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="labor_logs")
    work_date = models.DateField()
    task_description = models.CharField(max_length=200)
    attendance = models.CharField(max_length=20, choices=ATTENDANCE_CHOICES, default="full_day")
    wage_paid = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-work_date", "-created_at"]

    def __str__(self):
        return f"{self.worker.name} @ {self.farm.name} ({self.work_date})"


class Equipment(models.Model):
    CATEGORY_CHOICES = [
        ("tractor", "Tractor"),
        ("tiller", "Rotavator / Power Tiller"),
        ("sprayer", "Power Sprayer / Drone"),
        ("harvester", "Harvester / Thresher"),
        ("pump", "Irrigation Pump / Motor"),
    ]
    OWNERSHIP_CHOICES = [
        ("owned", "Owned"),
        ("rented", "Rented / Custom Hiring"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="equipment_list")
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="tractor")
    ownership = models.CharField(max_length=20, choices=OWNERSHIP_CHOICES, default="rented")
    hourly_rate = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("800.00"))
    vendor_name = models.CharField(max_length=120, blank=True, help_text="Rental center or owner name")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.get_ownership_display()})"


class EquipmentUsageLog(models.Model):
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="equipment_logs")
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, related_name="usage_logs")
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="equipment_logs")
    used_date = models.DateField()
    hours_used = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal("2.00"))
    fuel_cost = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    rental_cost = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    notes = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-used_date", "-created_at"]

    @property
    def total_cost(self):
        return (self.fuel_cost or Decimal("0.00")) + (self.rental_cost or Decimal("0.00"))
