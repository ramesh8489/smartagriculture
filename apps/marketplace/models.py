from decimal import Decimal
from django.db import models
from apps.farmers.models import Farmer, Farm
from apps.crops.models import Crop


class HarvestListing(models.Model):
    GRADE_CHOICES = [
        ("grade_a", "Grade A (Premium)"),
        ("grade_b", "Grade B (Standard)"),
        ("organic", "Certified Organic"),
    ]
    STATUS_CHOICES = [
        ("open", "Open for Orders"),
        ("reserved", "Reserved"),
        ("sold_out", "Sold Out"),
        ("closed", "Closed"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="harvest_listings")
    farm = models.ForeignKey(Farm, on_delete=models.SET_NULL, null=True, blank=True)
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name="harvest_listings")
    title = models.CharField(max_length=180)
    available_quantity_kg = models.DecimalField(max_digits=10, decimal_places=2)
    price_per_kg = models.DecimalField(max_digits=8, decimal_places=2)
    quality_grade = models.CharField(max_length=20, choices=GRADE_CHOICES, default="grade_a")
    harvest_date = models.DateField()
    location = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="open")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.available_quantity_kg} kg @ ₹{self.price_per_kg}/kg)"


class BuyerOrder(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending Approval"),
        ("accepted", "Accepted"),
        ("dispatched", "Dispatched"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    listing = models.ForeignKey(HarvestListing, on_delete=models.CASCADE, related_name="orders")
    buyer_user = models.ForeignKey(Farmer, on_delete=models.SET_NULL, null=True, blank=True, related_name="placed_orders")
    buyer_name = models.CharField(max_length=120)
    buyer_phone = models.CharField(max_length=15)
    quantity_kg = models.DecimalField(max_digits=10, decimal_places=2)
    offered_price_per_kg = models.DecimalField(max_digits=8, decimal_places=2)
    delivery_notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def total_value(self):
        return (self.quantity_kg or Decimal("0")) * (self.offered_price_per_kg or Decimal("0"))
