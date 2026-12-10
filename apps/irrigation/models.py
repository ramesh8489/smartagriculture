from django.db import models
from apps.crops.models import CropCycle


class IrrigationSchedule(models.Model):
    METHOD_CHOICES = [
        ("drip", "Drip"), ("sprinkler", "Sprinkler"), ("flood", "Flood"), ("manual", "Manual"),
    ]

    crop_cycle = models.ForeignKey(CropCycle, on_delete=models.CASCADE, related_name="irrigation_schedules")
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, default="drip")
    frequency_days = models.PositiveIntegerField(help_text="Irrigate every N days")
    water_required_liters_per_acre = models.DecimalField(max_digits=10, decimal_places=2)
    next_scheduled_date = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["next_scheduled_date"]

    def __str__(self):
        return f"{self.crop_cycle} - every {self.frequency_days}d ({self.method})"


class IrrigationLog(models.Model):
    """History of actual irrigation events (what really happened vs. the plan)."""

    schedule = models.ForeignKey(IrrigationSchedule, on_delete=models.CASCADE, related_name="logs")
    irrigated_on = models.DateField()
    water_used_liters = models.DecimalField(max_digits=10, decimal_places=2)
    duration_minutes = models.PositiveIntegerField(blank=True, null=True)
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-irrigated_on"]

    def __str__(self):
        return f"{self.schedule.crop_cycle} irrigated on {self.irrigated_on}"
