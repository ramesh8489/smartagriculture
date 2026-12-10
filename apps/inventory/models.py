from datetime import date, timedelta
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Sum

from apps.farmers.models import Farmer, Farm
from apps.crops.models import Crop, CropCycle
from apps.analytics.models import Expense


class Supplier(models.Model):
    """Agro-dealer, seed producer, fertilizer agency, or equipment supplier."""

    CATEGORY_CHOICES = [
        ("seeds", "Seed Producer & Distributor"),
        ("fertilizers", "Fertilizer & Chemical Agency"),
        ("pesticides", "Agrochemicals & Crop Protection"),
        ("machinery", "Farm Machinery & Equipment"),
        ("multi_input", "General Agri-Inputs Dealer"),
        ("other", "Other Supplier"),
    ]

    farmer = models.ForeignKey(
        Farmer, on_delete=models.CASCADE, related_name="suppliers", null=True, blank=True,
        help_text="Owning farmer for multi-tenant isolation (null for platform shared vendors)"
    )
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="multi_input")
    contact_person = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    gst_number = models.CharField(max_length=30, blank=True, help_text="GSTIN / Tax Registration Number")
    license_number = models.CharField(
        max_length=60, blank=True,
        help_text="Dealer License / Insecticides Act / FCO Registration"
    )
    payment_terms = models.CharField(
        max_length=100, blank=True,
        help_text="e.g., Immediate, Net 15, Net 30, Credit on Harvest"
    )
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["farmer", "is_active"]),
            models.Index(fields=["name"]),
        ]

    def __str__(self):
        return self.name

    @property
    def total_purchases_count(self):
        return self.transactions.filter(transaction_type="purchase").count()

    @property
    def total_purchases_amount(self):
        val = self.transactions.filter(transaction_type="purchase").aggregate(
            total=Sum("total_cost")
        )["total"]
        return val or Decimal("0.00")


class InventoryItem(models.Model):
    """Inventory item catalog record for seeds, fertilizers, chemicals, and supplies."""

    CATEGORY_CHOICES = [
        ("seeds", "Seeds & Planting Material"),
        ("fertilizer", "Fertilizers & Nutrients"),
        ("pesticide", "Pesticides & Crop Protection"),
        ("supplies", "Farm Supplies & Hardware"),
        ("feed", "Livestock Feed & Fodder"),
        ("other", "Other Inputs"),
    ]

    UNIT_CHOICES = [
        ("kg", "Kilograms (kg)"),
        ("quintal", "Quintals (q)"),
        ("tonne", "Metric Tonnes (t)"),
        ("liter", "Liters (L)"),
        ("ml", "Milliliters (ml)"),
        ("gram", "Grams (g)"),
        ("bag", "Bags"),
        ("bottle", "Bottles"),
        ("packet", "Packets"),
        ("piece", "Pieces / Units"),
    ]

    farmer = models.ForeignKey(
        Farmer, on_delete=models.CASCADE, related_name="inventory_items"
    )
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    crop = models.ForeignKey(
        Crop, on_delete=models.SET_NULL, null=True, blank=True, related_name="inventory_items",
        help_text="Optional link if this input is dedicated to a specific crop type"
    )
    unit = models.CharField(max_length=20, choices=UNIT_CHOICES, default="kg")
    minimum_threshold = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00"),
        help_text="Safety stock threshold; triggers low-stock alert when available stock is at or below this level"
    )
    reorder_quantity = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00"),
        help_text="Standard reorder quantity recommendation"
    )
    preferred_supplier = models.ForeignKey(
        Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name="preferred_items"
    )
    sku = models.CharField(max_length=50, blank=True, help_text="SKU / Barcode / Internal Item Code")
    storage_location = models.CharField(
        max_length=120, blank=True,
        help_text="e.g., Barn A, Chemical Locker, Storage Shed 2, Silo 1"
    )
    unit_cost_estimate = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00"),
        help_text="Standard estimated cost per unit in INR"
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["category", "name"]
        indexes = [
            models.Index(fields=["farmer", "category"]),
            models.Index(fields=["farmer", "name"]),
        ]
        unique_together = [("farmer", "name", "category")]

    def __str__(self):
        return f"{self.name} ({self.get_unit_display()})"

    def clean(self):
        super().clean()
        errors = {}
        if self.minimum_threshold is not None and self.minimum_threshold < Decimal("0.00"):
            errors["minimum_threshold"] = "Minimum threshold cannot be negative."
        if self.reorder_quantity is not None and self.reorder_quantity < Decimal("0.00"):
            errors["reorder_quantity"] = "Reorder quantity cannot be negative."
        if self.unit_cost_estimate is not None and self.unit_cost_estimate < Decimal("0.00"):
            errors["unit_cost_estimate"] = "Unit cost estimate cannot be negative."
        if errors:
            raise ValidationError(errors)

    def calculate_stock(self):
        """
        Calculates verified available stock balance directly from the validated transaction ledger.
        Inward transactions (purchases, surplus adjustments) add to stock.
        Outward transactions (field issues, wastage/damage, supplier returns, deficit adjustments) deduct from stock.
        """
        inward = self.transactions.filter(
            transaction_type__in=["purchase", "adjustment_add"]
        ).aggregate(total=Sum("quantity"))["total"] or Decimal("0.00")

        outward = self.transactions.filter(
            transaction_type__in=["issue", "waste", "return", "adjustment_sub"]
        ).aggregate(total=Sum("quantity"))["total"] or Decimal("0.00")

        balance = inward - outward
        return max(Decimal("0.00"), balance)

    @property
    def current_stock(self):
        """Live calculated stock."""
        return self.calculate_stock()

    @property
    def is_out_of_stock(self):
        return self.current_stock <= Decimal("0.00")

    @property
    def is_low_stock(self):
        if self.minimum_threshold > Decimal("0.00"):
            return self.current_stock <= self.minimum_threshold
        return False

    @property
    def stock_status(self):
        stock = self.current_stock
        if stock <= Decimal("0.00"):
            return "out_of_stock"
        if self.minimum_threshold > Decimal("0.00") and stock <= self.minimum_threshold:
            return "low_stock"
        return "adequate"

    @property
    def stock_status_badge(self):
        status = self.stock_status
        if status == "out_of_stock":
            return {"label": "Out of Stock", "class": "danger", "icon": "bi-slash-circle"}
        if status == "low_stock":
            return {"label": "Low Stock", "class": "warning", "icon": "bi-exclamation-triangle"}
        return {"label": "Adequate", "class": "success", "icon": "bi-check-circle"}

    @property
    def stock_valuation(self):
        """Estimated total inventory value based on current stock and unit price estimate."""
        return (self.current_stock * self.unit_cost_estimate).quantize(Decimal("0.01"))

    @property
    def expiring_batches_count(self):
        """Count of inward purchase batches expiring within the next 30 days."""
        today = date.today()
        cutoff = today + timedelta(days=30)
        return self.transactions.filter(
            transaction_type="purchase",
            expiry_date__isnull=False,
            expiry_date__gte=today,
            expiry_date__lte=cutoff
        ).count()

    @property
    def expired_batches_count(self):
        """Count of inward purchase batches with past expiry date."""
        today = date.today()
        return self.transactions.filter(
            transaction_type="purchase",
            expiry_date__isnull=False,
            expiry_date__lt=today
        ).count()


class StockTransaction(models.Model):
    """
    Individual stock movement event (Purchase, Issue, Wastage, Return, or Adjustment).
    Guarantees strict auditability and prevents arbitrary negative balances.
    """

    TRANSACTION_CHOICES = [
        ("purchase", "Purchase / Stock Inward"),
        ("issue", "Field Issue / Crop Usage"),
        ("waste", "Damage / Spoilage / Expired Discard"),
        ("return", "Return to Supplier"),
        ("adjustment_add", "Audit Adjustment (Surplus +)"),
        ("adjustment_sub", "Audit Adjustment (Shortage -)"),
    ]

    INWARD_TYPES = {"purchase", "adjustment_add"}
    OUTWARD_TYPES = {"issue", "waste", "return", "adjustment_sub"}

    farmer = models.ForeignKey(
        Farmer, on_delete=models.CASCADE, related_name="inventory_transactions"
    )
    item = models.ForeignKey(
        InventoryItem, on_delete=models.CASCADE, related_name="transactions"
    )
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_CHOICES)
    quantity = models.DecimalField(
        max_digits=10, decimal_places=2,
        help_text="Transaction quantity in item's unit"
    )
    unit_price = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00"),
        help_text="Unit cost or purchase price in INR"
    )
    total_cost = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00"),
        help_text="Computed total value (quantity * unit_price)"
    )
    date = models.DateField(default=date.today, help_text="Movement date")
    batch_number = models.CharField(
        max_length=60, blank=True,
        help_text="Manufacturer batch / lot number"
    )
    expiry_date = models.DateField(
        null=True, blank=True,
        help_text="Product expiration date (critical for agrochemicals and hybrid seeds)"
    )
    supplier = models.ForeignKey(
        Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name="transactions",
        help_text="Supplier vendor for purchases or returns"
    )
    invoice_number = models.CharField(
        max_length=60, blank=True,
        help_text="Supplier bill / invoice / challan number"
    )
    # Integration with Crop & Farm Modules
    crop_cycle = models.ForeignKey(
        CropCycle, on_delete=models.SET_NULL, null=True, blank=True, related_name="inventory_issues",
        help_text="Field planting cycle this input was consumed for"
    )
    crop = models.ForeignKey(
        Crop, on_delete=models.SET_NULL, null=True, blank=True, related_name="inventory_issues"
    )
    farm = models.ForeignKey(
        Farm, on_delete=models.SET_NULL, null=True, blank=True, related_name="inventory_issues"
    )
    purpose = models.CharField(
        max_length=150, blank=True,
        help_text="e.g. Sowing Rabi wheat, Basal fertilizer dressing, Locust outbreak spray"
    )
    notes = models.TextField(blank=True)
    # Integration with Analytics Expense Module
    expense = models.ForeignKey(
        Expense, on_delete=models.SET_NULL, null=True, blank=True, related_name="inventory_transactions",
        help_text="Mirrored expense record in farm analytics"
    )
    auto_record_expense = models.BooleanField(
        default=True,
        help_text="Automatically create/update matching Expense in Farm Analytics for purchases"
    )
    created_by = models.ForeignKey(
        Farmer, on_delete=models.SET_NULL, null=True, blank=True, related_name="recorded_inventory_transactions"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-id"]
        indexes = [
            models.Index(fields=["farmer", "transaction_type"]),
            models.Index(fields=["item", "date"]),
            models.Index(fields=["expiry_date"]),
        ]

    def __str__(self):
        sign = "+" if self.is_inward else "-"
        return f"{self.item.name} | {sign}{self.quantity} {self.item.unit} ({self.get_transaction_type_display()})"

    @property
    def is_inward(self):
        return self.transaction_type in self.INWARD_TYPES

    @property
    def is_outward(self):
        return self.transaction_type in self.OUTWARD_TYPES

    @property
    def expiry_status(self):
        if not self.expiry_date:
            return None
        today = date.today()
        if self.expiry_date < today:
            return {"status": "expired", "badge": "danger", "label": "Expired"}
        if self.expiry_date <= today + timedelta(days=30):
            days_left = (self.expiry_date - today).days
            return {"status": "expiring_soon", "badge": "warning", "label": f"Expiring in {days_left}d"}
        return {"status": "good", "badge": "success", "label": "Valid"}

    def clean(self):
        super().clean()
        errors = {}

        if self.quantity is not None and self.quantity <= Decimal("0.00"):
            errors["quantity"] = "Quantity must be strictly greater than 0."

        if self.unit_price is not None and self.unit_price < Decimal("0.00"):
            errors["unit_price"] = "Unit price cannot be negative."

        if self.date and self.date > date.today():
            errors["date"] = "Transaction date cannot be in the future."

        # Stock availability check for outward transactions
        if self.item_id and self.quantity and self.is_outward:
            # Calculate current stock excluding this instance if it was already saved
            inward = self.item.transactions.filter(
                transaction_type__in=self.INWARD_TYPES
            ).exclude(pk=self.pk).aggregate(total=Sum("quantity"))["total"] or Decimal("0.00")

            outward = self.item.transactions.filter(
                transaction_type__in=self.OUTWARD_TYPES
            ).exclude(pk=self.pk).aggregate(total=Sum("quantity"))["total"] or Decimal("0.00")

            available = max(Decimal("0.00"), inward - outward)

            if self.quantity > available:
                errors["quantity"] = (
                    f"Insufficient stock for '{self.item.name}'. "
                    f"Available: {available} {self.item.unit}, "
                    f"requested: {self.quantity} {self.item.unit}. "
                    "Transactions cannot cause negative stock."
                )

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        # Auto calculate total cost if not explicitly set
        if self.quantity and self.unit_price:
            self.total_cost = (self.quantity * self.unit_price).quantize(Decimal("0.01"))
        elif self.quantity and not self.unit_price and self.item:
            self.unit_price = self.item.unit_cost_estimate
            self.total_cost = (self.quantity * self.unit_price).quantize(Decimal("0.01"))

        # Inherit farm and crop from crop_cycle if selected
        if self.crop_cycle:
            if not self.farm_id:
                self.farm = self.crop_cycle.farm
            if not self.crop_id:
                self.crop = self.crop_cycle.crop

        self.full_clean()
        super().save(*args, **kwargs)
