from decimal import Decimal
from django.db import models
from apps.farmers.models import Farmer, Farm


class LivestockGroup(models.Model):
    ANIMAL_TYPE_CHOICES = [
        ("dairy_cow", "Dairy Cow"),
        ("buffalo", "Buffalo"),
        ("goat", "Goat"),
        ("sheep", "Sheep"),
        ("poultry", "Poultry / Chicken"),
        ("duck", "Duck"),
        ("other", "Other Livestock"),
    ]
    HEALTH_CHOICES = [
        ("healthy", "Healthy"),
        ("under_treatment", "Under Treatment"),
        ("quarantine", "Quarantine"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="livestock_groups")
    farm = models.ForeignKey(Farm, on_delete=models.SET_NULL, null=True, blank=True, related_name="livestock_groups")
    name = models.CharField(max_length=150, help_text="e.g. HF Dairy Shed, Country Poultry Batch 1")
    animal_type = models.CharField(max_length=30, choices=ANIMAL_TYPE_CHOICES, default="dairy_cow")
    breed = models.CharField(max_length=100, blank=True, help_text="e.g. Kangeyam, Holstein Friesian, Aseel")
    count = models.PositiveIntegerField(default=1)
    acquired_date = models.DateField(null=True, blank=True)
    health_status = models.CharField(max_length=25, choices=HEALTH_CHOICES, default="healthy")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.count} {self.get_animal_type_display()})"


class DailyYieldLog(models.Model):
    YIELD_TYPE_CHOICES = [
        ("milk_liters", "Milk (Liters)"),
        ("eggs_count", "Eggs (Count)"),
        ("manure_kg", "Farmyard Manure / Wool (kg)"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="livestock_yields")
    group = models.ForeignKey(LivestockGroup, on_delete=models.CASCADE, related_name="yield_logs")
    log_date = models.DateField()
    yield_type = models.CharField(max_length=25, choices=YIELD_TYPE_CHOICES, default="milk_liters")
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    revenue_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    feed_cost = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    notes = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-log_date", "-created_at"]

    def __str__(self):
        return f"{self.group.name}: {self.quantity} ({self.get_yield_type_display()}) on {self.log_date}"


class VaccinationSchedule(models.Model):
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="vaccination_schedules")
    group = models.ForeignKey(LivestockGroup, on_delete=models.CASCADE, related_name="vaccinations")
    vaccine_name = models.CharField(max_length=150, help_text="e.g. FMD Vaccine, Ranikhet, PPR")
    administered_date = models.DateField(null=True, blank=True)
    next_due_date = models.DateField()
    vet_name = models.CharField(max_length=120, blank=True)
    cost = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    is_completed = models.BooleanField(default=False)
    notes = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["is_completed", "next_due_date"]

    def __str__(self):
        return f"{self.vaccine_name} for {self.group.name} (Due: {self.next_due_date})"
