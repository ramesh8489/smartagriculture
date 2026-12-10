from decimal import Decimal
from datetime import date
from django.core.exceptions import ValidationError
from django.db import models
from apps.farmers.models import Farmer
from apps.crops.models import Crop, CropCycle


class Buyer(models.Model):
    """Customer / Buyer profile purchasing farm harvests."""

    farmer = models.ForeignKey(
        Farmer, on_delete=models.CASCADE, related_name="buyers", null=True, blank=True
    )
    name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)
    company_name = models.CharField(max_length=150, blank=True)
    gst_number = models.CharField(max_length=20, blank=True, help_text="GST / Tax Identification Number")
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        comp = f" ({self.company_name})" if self.company_name else ""
        return f"{self.name}{comp}"


# Alias for explicit domain semantics and prompt requirement reference
Customer = Buyer


class Sale(models.Model):
    """Crop sale transaction with quantity, unit pricing, discounts, and payment tracking."""

    PAYMENT_STATUS = [
        ("pending", "Pending"),
        ("partial", "Partial"),
        ("paid", "Paid"),
    ]

    UNIT_CHOICES = [
        ("kg", "Kilogram (kg)"),
        ("quintal", "Quintal (100 kg)"),
        ("ton", "Metric Ton (1,000 kg)"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="sales")
    buyer = models.ForeignKey(Buyer, on_delete=models.PROTECT, related_name="purchases")
    crop = models.ForeignKey(Crop, on_delete=models.PROTECT, related_name="sales")
    crop_cycle = models.ForeignKey(
        CropCycle, on_delete=models.SET_NULL, null=True, blank=True, related_name="sales"
    )
    unit = models.CharField(max_length=20, choices=UNIT_CHOICES, default="kg")
    quantity_kg = models.DecimalField(
        max_digits=10, decimal_places=2, help_text="Total harvest quantity sold in kg"
    )
    price_per_kg = models.DecimalField(
        max_digits=10, decimal_places=2, help_text="Unit selling price per kg in INR"
    )
    sale_date = models.DateField(help_text="Transaction date")
    payment_status = models.CharField(max_length=10, choices=PAYMENT_STATUS, default="pending")
    amount_paid = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00"), help_text="Amount received to date"
    )
    discount_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00"), help_text="Discount given to buyer"
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-sale_date", "-created_at"]

    def __str__(self):
        return f"{self.crop.name} - {self.quantity_kg}kg to {self.buyer.name} (₹{self.total_amount})"

    @property
    def subtotal(self):
        if self.quantity_kg is not None and self.price_per_kg is not None:
            return (self.quantity_kg * self.price_per_kg).quantize(Decimal("0.01"))
        return Decimal("0.00")

    @property
    def total_amount(self):
        disc = self.discount_amount or Decimal("0.00")
        tot = self.subtotal - disc
        return max(Decimal("0.00"), tot).quantize(Decimal("0.01"))

    @property
    def balance_due(self):
        paid = self.amount_paid or Decimal("0.00")
        bal = self.total_amount - paid
        return max(Decimal("0.00"), bal).quantize(Decimal("0.01"))

    @property
    def quantity_quintals(self):
        if self.quantity_kg is not None:
            return (self.quantity_kg / Decimal("100")).quantize(Decimal("0.01"))
        return Decimal("0.00")

    @property
    def price_per_quintal(self):
        if self.price_per_kg is not None:
            return (self.price_per_kg * Decimal("100")).quantize(Decimal("0.01"))
        return Decimal("0.00")

    def clean(self):
        super().clean()
        errors = {}

        if self.quantity_kg is not None and self.quantity_kg <= Decimal("0.00"):
            errors["quantity_kg"] = "Quantity must be greater than 0 kg."

        if self.price_per_kg is not None and self.price_per_kg <= Decimal("0.00"):
            errors["price_per_kg"] = "Price per kg must be greater than ₹0.00."

        if self.discount_amount is not None and self.discount_amount < Decimal("0.00"):
            errors["discount_amount"] = "Discount cannot be negative."

        if self.subtotal and self.discount_amount and self.discount_amount > self.subtotal:
            errors["discount_amount"] = f"Discount (₹{self.discount_amount}) cannot exceed subtotal (₹{self.subtotal})."

        if self.amount_paid is not None:
            if self.amount_paid < Decimal("0.00"):
                errors["amount_paid"] = "Amount paid cannot be negative."
            elif self.total_amount and self.amount_paid > self.total_amount:
                errors["amount_paid"] = (
                    f"Amount paid (₹{self.amount_paid}) cannot exceed total invoice amount (₹{self.total_amount})."
                )

        if self.sale_date and self.sale_date > date.today():
            errors["sale_date"] = "Sale date cannot be in the future."

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.clean()
        # Automatically update payment status based on amount paid vs total
        if self.amount_paid >= self.total_amount and self.total_amount > Decimal("0.00"):
            self.payment_status = "paid"
        elif self.amount_paid > Decimal("0.00"):
            self.payment_status = "partial"
        else:
            self.payment_status = "pending"

        super().save(*args, **kwargs)


class Invoice(models.Model):
    """Formal tax invoice generated for a completed harvest sale."""

    sale = models.OneToOneField(Sale, on_delete=models.CASCADE, related_name="invoice")
    invoice_number = models.CharField(max_length=40, unique=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    pdf_file = models.FileField(upload_to="invoices/", blank=True, null=True)

    class Meta:
        ordering = ["-generated_at"]

    def __str__(self):
        return f"{self.invoice_number} ({self.sale.buyer.name})"

    def save(self, *args, **kwargs):
        if not self.invoice_number and self.sale_id:
            year = self.sale.sale_date.year if self.sale.sale_date else date.today().year
            self.invoice_number = f"INV-{year}-{self.sale_id:05d}"
        super().save(*args, **kwargs)
