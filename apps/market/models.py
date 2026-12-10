from decimal import Decimal
from django.db import models
from django.utils import timezone
from apps.crops.models import Crop
from apps.farmers.models import Farmer


class Market(models.Model):
    """A physical mandi / agricultural market yard."""

    MARKET_TYPE_CHOICES = [
        ("apmc", "APMC Mandi"),
        ("wholesale", "Wholesale Yard"),
        ("farmers_market", "Uzhavar Sandhai / Farmers Market"),
        ("private", "Private / FPO Center"),
    ]

    name = models.CharField(max_length=150)
    location = models.CharField(max_length=150)
    district = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    market_type = models.CharField(max_length=30, choices=MARKET_TYPE_CHOICES, default="apmc")
    contact_phone = models.CharField(max_length=20, blank=True)

    class Meta:
        unique_together = ("name", "location")
        ordering = ["state", "district", "name"]

    def __str__(self):
        return f"{self.name}, {self.location}"


class MarketPrice(models.Model):
    """
    Price observation for a crop at a market on a given observation date.
    Stores source, market location, unit, currency and observation date.
    """

    UNIT_CHOICES = [
        ("quintal", "Quintal (100 kg)"),
        ("kg", "Kilogram (1 kg)"),
        ("ton", "Metric Ton (1,000 kg)"),
    ]

    market = models.ForeignKey(Market, on_delete=models.CASCADE, related_name="prices")
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name="market_prices")
    date = models.DateField(help_text="Observation date")
    min_price_per_quintal = models.DecimalField(
        max_digits=10, decimal_places=2, help_text="Minimum price in normalized ₹/quintal"
    )
    max_price_per_quintal = models.DecimalField(
        max_digits=10, decimal_places=2, help_text="Maximum price in normalized ₹/quintal"
    )
    modal_price_per_quintal = models.DecimalField(
        max_digits=10, decimal_places=2, help_text="Modal (most common) price in normalized ₹/quintal"
    )

    # Metadata & provenance
    source = models.CharField(
        max_length=150, default="Agmarknet / APMC", help_text="Official data source"
    )
    market_location = models.CharField(
        max_length=150, blank=True, help_text="Mandi town / city location"
    )
    unit = models.CharField(
        max_length=20, choices=UNIT_CHOICES, default="quintal", help_text="Recorded pricing unit"
    )
    currency = models.CharField(
        max_length=10, default="INR", help_text="Currency code (e.g. INR)"
    )
    is_estimate = models.BooleanField(
        default=False,
        help_text="Clearly labels whether this price is estimated/projected vs actual observed transaction",
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-date", "crop__name"]
        unique_together = ("market", "crop", "date")

    def __str__(self):
        tag = " [ESTIMATE]" if self.is_estimate else ""
        return f"{self.crop.name} @ {self.market.name} on {self.date}: ₹{self.modal_price_per_quintal}/qtl{tag}"

    def save(self, *args, **kwargs):
        if not self.market_location and self.market:
            self.market_location = self.market.location
        super().save(*args, **kwargs)

    @property
    def price_per_kg(self):
        """Price per kilogram derived from normalized quintal price (1 quintal = 100 kg)."""
        if self.modal_price_per_quintal is not None:
            return (self.modal_price_per_quintal / Decimal("100")).quantize(Decimal("0.01"))
        return Decimal("0.00")

    @property
    def min_price_per_kg(self):
        if self.min_price_per_quintal is not None:
            return (self.min_price_per_quintal / Decimal("100")).quantize(Decimal("0.01"))
        return Decimal("0.00")

    @property
    def max_price_per_kg(self):
        if self.max_price_per_quintal is not None:
            return (self.max_price_per_quintal / Decimal("100")).quantize(Decimal("0.01"))
        return Decimal("0.00")

    @classmethod
    def normalize_to_quintal(cls, price_amount, unit):
        """
        Normalizes any input price amount into INR per Quintal (100 kg).
        - kg -> multiply by 100
        - ton -> divide by 10
        - quintal -> unchanged
        """
        amt = Decimal(str(price_amount))
        unit = (unit or "quintal").lower()
        if unit == "kg":
            return amt * Decimal("100")
        elif unit == "ton":
            return amt / Decimal("10")
        return amt


class PriceAlert(models.Model):
    """
    Configurable target-price alert for a farmer.
    Notifies farmer when mandi prices reach or cross their target threshold.
    """

    CONDITION_CHOICES = [
        ("above", "Reaches or Exceeds (≥ Target)"),
        ("below", "Drops to or Below (≤ Target)"),
    ]

    UNIT_CHOICES = [
        ("quintal", "₹ per Quintal (100 kg)"),
        ("kg", "₹ per kg"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="price_alerts")
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name="price_alerts")
    market = models.ForeignKey(
        Market,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="price_alerts",
        help_text="Specific market (leave empty for Any Market)",
    )
    target_price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Target threshold price")
    unit = models.CharField(max_length=20, choices=UNIT_CHOICES, default="quintal")
    condition = models.CharField(max_length=10, choices=CONDITION_CHOICES, default="above")
    is_active = models.BooleanField(default=True)
    triggered = models.BooleanField(default=False)
    last_triggered_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        mandi = self.market.name if self.market else "Any Mandi"
        cond_sym = "≥" if self.condition == "above" else "≤"
        return f"Alert: {self.crop.name} @ {mandi} {cond_sym} ₹{self.target_price}/{self.unit}"

    @property
    def target_price_quintal(self):
        """Returns the target price normalized to per-quintal for consistent matching."""
        if self.unit == "kg":
            return self.target_price * Decimal("100")
        return self.target_price

    def evaluate_against_price(self, price_obj):
        """
        Evaluates this alert against a MarketPrice observation.
        If condition is met and alert is active, dispatches notification and updates status.
        """
        if not self.is_active:
            return False

        if price_obj.crop_id != self.crop_id:
            return False

        if self.market_id and price_obj.market_id != self.market_id:
            return False

        current_modal = price_obj.modal_price_per_quintal
        threshold = self.target_price_quintal

        is_met = False
        if self.condition == "above" and current_modal >= threshold:
            is_met = True
        elif self.condition == "below" and current_modal <= threshold:
            is_met = True

        if is_met:
            from django.utils import timezone
            from apps.alerts.models import notify

            self.triggered = True
            self.last_triggered_at = timezone.now()
            self.save(update_fields=["triggered", "last_triggered_at"])

            cond_text = "surpassed" if self.condition == "above" else "fallen to"
            notify(
                self.farmer,
                "market",
                f"Mandi Price Alert: {self.crop.name} reached ₹{price_obj.modal_price_per_quintal}/qtl",
                (
                    f"Modal price for {self.crop.name} at {price_obj.market.name} has {cond_text} "
                    f"your target of ₹{self.target_price}/{self.unit} (Current: ₹{price_obj.modal_price_per_quintal}/qtl, "
                    f"₹{price_obj.price_per_kg}/kg on {price_obj.date})."
                ),
                severity="info" if self.condition == "above" else "warning",
            )
            return True
        return False
