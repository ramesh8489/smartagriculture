from decimal import Decimal
from datetime import date
from django.core.exceptions import ValidationError
from django.db import models
from apps.crops.models import Crop, CropCycle
from apps.farmers.models import Farmer


class Expense(models.Model):
    """Farm expense record (seed, fertilizer, pesticide, labour, transport, etc.)."""

    CATEGORY_CHOICES = [
        ("seeds", "Seeds & Saplings"),
        ("fertilizer", "Fertilizers & Nutrients"),
        ("pesticide", "Pesticides & Crop Protection"),
        ("labor", "Field Labour & Operations"),
        ("equipment", "Machinery, Fuel & Equipment"),
        ("irrigation", "Irrigation & Water Charges"),
        ("transport", "Transportation & Mandi Logistics"),
        ("other", "Other Operational Overheads"),
    ]

    DIRECT_COST_CATEGORIES = {"seeds", "fertilizer", "pesticide", "labor", "irrigation"}
    OPERATING_COST_CATEGORIES = {"equipment", "transport", "other"}

    farmer = models.ForeignKey(
        Farmer, on_delete=models.CASCADE, related_name="expenses", null=True, blank=True
    )
    crop = models.ForeignKey(
        Crop, on_delete=models.SET_NULL, null=True, blank=True, related_name="expenses"
    )
    crop_cycle = models.ForeignKey(
        CropCycle, on_delete=models.SET_NULL, null=True, blank=True, related_name="expenses"
    )
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="other")
    amount = models.DecimalField(max_digits=10, decimal_places=2, help_text="Expense cost in INR")
    date = models.DateField(help_text="Transaction date")
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-date", "-id"]

    def __str__(self):
        crop_label = f" ({self.crop.name})" if self.crop else ""
        return f"{self.get_category_display()}{crop_label}: ₹{self.amount}"

    @property
    def is_direct_cost(self):
        """Returns True if this is a direct crop production cost (used in Gross Profit)."""
        return self.category in self.DIRECT_COST_CATEGORIES

    @property
    def is_operating_cost(self):
        """Returns True if this is an operating overhead (transport, machinery, etc.)."""
        return self.category in self.OPERATING_COST_CATEGORIES

    def clean(self):
        super().clean()
        errors = {}
        if self.amount is not None and self.amount <= Decimal("0.00"):
            errors["amount"] = "Expense amount must be greater than ₹0.00."
        if self.date and self.date > date.today():
            errors["date"] = "Expense date cannot be in the future."
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.clean()
        if self.crop_cycle:
            if not self.farmer_id:
                self.farmer = self.crop_cycle.farmer
            if not self.crop_id:
                self.crop = self.crop_cycle.crop
        super().save(*args, **kwargs)
