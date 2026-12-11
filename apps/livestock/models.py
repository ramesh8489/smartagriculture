from decimal import Decimal
from django.db import models
from apps.farmers.models import Farmer, Farm


SPECIES_META = {
    "cow": {
        "label": "Cow (Dairy Cattle)",
        "tamil": "பசு மாடு",
        "icon": "bi-droplet-half",
        "color": "success",
        "badge": "Dairy & Breeding",
        "default_yield": "milk_liters",
        "birth_label": "Calving",
        "housing_label": "Dairy Barn / Shed",
        "common_vaccines": "FMD, Brucellosis, HS, BQ",
    },
    "buffalo": {
        "label": "Buffalo",
        "tamil": "எருமை",
        "icon": "bi-water",
        "color": "primary",
        "badge": "High-Fat Dairy",
        "default_yield": "milk_liters",
        "birth_label": "Calving",
        "housing_label": "Buffalo Shed",
        "common_vaccines": "FMD, HS, Anthrax",
    },
    "goat": {
        "label": "Goat",
        "tamil": "வெள்ளாடு",
        "icon": "bi-award",
        "color": "warning",
        "badge": "Meat & Milk",
        "default_yield": "meat_live_weight_kg",
        "birth_label": "Kidding",
        "housing_label": "Goat Pen / Stall",
        "common_vaccines": "PPR, ET, FMD, Goat Pox",
    },
    "sheep": {
        "label": "Sheep",
        "tamil": "செம்மறியாடு",
        "icon": "bi-cloud",
        "color": "info",
        "badge": "Meat & Wool",
        "default_yield": "meat_live_weight_kg",
        "birth_label": "Lambing",
        "housing_label": "Sheep Fold / Pen",
        "common_vaccines": "ET, PPR, Sheep Pox",
    },
    "hen": {
        "label": "Hen / Poultry",
        "tamil": "கோழிப் பண்ணை",
        "icon": "bi-egg",
        "color": "danger",
        "badge": "Layers & Broilers",
        "default_yield": "eggs_count",
        "birth_label": "Hatching",
        "housing_label": "Poultry Coop / Shed",
        "common_vaccines": "Ranikhet (RD), IBD, Marek's, Fowl Pox",
    },
    "pig": {
        "label": "Pig / Swine",
        "tamil": "பன்றி வளர்ப்பு",
        "icon": "bi-piggy-bank",
        "color": "secondary",
        "badge": "Swine & Breeding",
        "default_yield": "meat_live_weight_kg",
        "birth_label": "Farrowing",
        "housing_label": "Pigsty / Pen",
        "common_vaccines": "Classical Swine Fever (CSF), FMD",
    },
    "duck": {
        "label": "Duck / Other",
        "tamil": "வாத்து / பிற",
        "icon": "bi-feather",
        "color": "dark",
        "badge": "Eggs & Specialty",
        "default_yield": "eggs_count",
        "birth_label": "Hatching",
        "housing_label": "Duck Pond / Pen",
        "common_vaccines": "Duck Plague, Duck Cholera",
    },
}


class LivestockGroup(models.Model):
    ANIMAL_TYPE_CHOICES = [
        ("cow", "Cow (Dairy Cattle)"),
        ("buffalo", "Buffalo"),
        ("goat", "Goat"),
        ("sheep", "Sheep"),
        ("hen", "Hen / Poultry"),
        ("pig", "Pig / Swine"),
        ("duck", "Duck / Other"),
    ]
    HEALTH_CHOICES = [
        ("healthy", "Healthy"),
        ("under_treatment", "Under Treatment"),
        ("quarantine", "Quarantine"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="livestock_groups")
    farm = models.ForeignKey(Farm, on_delete=models.SET_NULL, null=True, blank=True, related_name="livestock_groups")
    name = models.CharField(max_length=150, help_text="e.g. HF Dairy Shed A, Pigsty Pen 1, Layer Coop 2")
    animal_type = models.CharField(max_length=30, choices=ANIMAL_TYPE_CHOICES, default="cow")
    breed = models.CharField(max_length=100, blank=True, help_text="e.g. Kangeyam, Tellicherry, Aseel, Large White Yorkshire")
    count = models.PositiveIntegerField(default=1)
    shed_location = models.CharField(max_length=120, blank=True, help_text="Barn, Pen, or Coop label")
    housing_capacity = models.PositiveIntegerField(null=True, blank=True)
    acquired_date = models.DateField(null=True, blank=True)
    health_status = models.CharField(max_length=25, choices=HEALTH_CHOICES, default="healthy")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["animal_type", "name"]

    def __str__(self):
        return f"{self.name} ({self.count} {self.get_animal_type_display()})"


class AnimalRecord(models.Model):
    GENDER_CHOICES = [
        ("female", "Female"),
        ("male", "Male"),
        ("mixed_batch", "Mixed / Batch"),
    ]
    PURPOSE_CHOICES = [
        ("dairy", "Dairy / Milk"),
        ("meat", "Meat / Fattening"),
        ("breeding", "Breeding Stock"),
        ("layers", "Egg Layers"),
        ("broiler", "Broiler"),
        ("dual", "Dual Purpose"),
    ]
    STATUS_CHOICES = [
        ("active", "Active"),
        ("lactating", "Lactating / Milking"),
        ("pregnant", "Pregnant / Gestating"),
        ("laying", "Laying"),
        ("sold", "Sold"),
        ("deceased", "Deceased"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="animal_records")
    group = models.ForeignKey(LivestockGroup, on_delete=models.CASCADE, related_name="animals")
    tag_id = models.CharField(max_length=60, help_text="Ear tag, ring ID, or batch code (e.g. COW-001)")
    nickname = models.CharField(max_length=100, blank=True)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, default="female")
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES, default="dairy")
    date_of_birth = models.DateField(null=True, blank=True)
    weight_kg = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["tag_id"]

    def __str__(self):
        label = f"{self.tag_id} - {self.nickname}" if self.nickname else self.tag_id
        return f"{label} ({self.group.get_animal_type_display()})"


class DailyYieldLog(models.Model):
    YIELD_TYPE_CHOICES = [
        ("milk_liters", "Milk (Liters)"),
        ("eggs_count", "Eggs (Count)"),
        ("meat_live_weight_kg", "Live Weight / Meat Gain (kg)"),
        ("wool_kg", "Wool (kg)"),
        ("manure_kg", "Farmyard Manure (kg)"),
        ("offspring_count", "Chicks / Piglets / Kids Born"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="livestock_yields")
    group = models.ForeignKey(LivestockGroup, on_delete=models.CASCADE, related_name="yield_logs")
    animal = models.ForeignKey(AnimalRecord, on_delete=models.SET_NULL, null=True, blank=True, related_name="yield_logs")
    log_date = models.DateField()
    yield_type = models.CharField(max_length=30, choices=YIELD_TYPE_CHOICES, default="milk_liters")
    morning_qty = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    evening_qty = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    fat_pct = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, help_text="Dairy Fat % (optional)")
    snf_pct = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, help_text="Dairy SNF % (optional)")
    feed_type = models.CharField(max_length=100, blank=True, help_text="e.g. Green Fodder, Concentrate, Layer Mash, Pig Grower")
    feed_quantity_kg = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    feed_cost = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    revenue_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    notes = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-log_date", "-created_at"]

    def __str__(self):
        return f"{self.group.name}: {self.quantity} ({self.get_yield_type_display()}) on {self.log_date}"


class BreedingRecord(models.Model):
    EVENT_TYPE_CHOICES = [
        ("ai_mating", "AI / Natural Mating"),
        ("pregnancy_check", "Pregnancy Confirmation"),
        ("birth_delivery", "Calving / Kidding / Lambing / Farrowing"),
        ("hatching", "Egg Incubation / Hatching"),
    ]
    STATUS_CHOICES = [
        ("pending", "Monitoring / Gestating"),
        ("confirmed", "Confirmed Pregnant / Fertile"),
        ("delivered", "Delivered / Hatched"),
        ("failed", "Failed / Repeat Service"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="breeding_records")
    group = models.ForeignKey(LivestockGroup, on_delete=models.CASCADE, related_name="breeding_records")
    animal = models.ForeignKey(AnimalRecord, on_delete=models.SET_NULL, null=True, blank=True, related_name="breeding_records")
    event_type = models.CharField(max_length=30, choices=EVENT_TYPE_CHOICES, default="ai_mating")
    service_date = models.DateField()
    expected_delivery_date = models.DateField(null=True, blank=True)
    actual_delivery_date = models.DateField(null=True, blank=True)
    offspring_count = models.PositiveIntegerField(default=0)
    sire_details = models.CharField(max_length=150, blank=True, help_text="Bull/Boar/Buck ID or AI straw code")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-service_date", "-created_at"]

    def __str__(self):
        return f"{self.group.name} - {self.get_event_type_display()} ({self.service_date})"


class VaccinationSchedule(models.Model):
    RECORD_KIND_CHOICES = [
        ("vaccination", "Vaccination"),
        ("deworming", "Deworming"),
        ("treatment", "Clinical Treatment"),
        ("checkup", "Routine Vet Checkup"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="vaccination_schedules")
    group = models.ForeignKey(LivestockGroup, on_delete=models.CASCADE, related_name="vaccinations")
    animal = models.ForeignKey(AnimalRecord, on_delete=models.SET_NULL, null=True, blank=True, related_name="vaccinations")
    record_kind = models.CharField(max_length=25, choices=RECORD_KIND_CHOICES, default="vaccination")
    vaccine_name = models.CharField(max_length=150, help_text="e.g. FMD, PPR, Ranikhet, Classical Swine Fever")
    diagnosis_or_medicine = models.CharField(max_length=200, blank=True)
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


class LivestockSale(models.Model):
    SALE_CATEGORY_CHOICES = [
        ("live_animal", "Live Animal / Bird Sale"),
        ("milk", "Milk / Dairy Sale"),
        ("eggs", "Eggs / Hatchery Sale"),
        ("meat", "Meat / Dressed Weight Sale"),
        ("manure", "Manure / Byproduct Sale"),
    ]
    PAYMENT_STATUS_CHOICES = [
        ("paid", "Paid"),
        ("pending", "Pending"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="livestock_sales")
    group = models.ForeignKey(LivestockGroup, on_delete=models.CASCADE, related_name="sales")
    animal = models.ForeignKey(AnimalRecord, on_delete=models.SET_NULL, null=True, blank=True, related_name="sales")
    sale_date = models.DateField()
    sale_category = models.CharField(max_length=25, choices=SALE_CATEGORY_CHOICES, default="live_animal")
    buyer_name = models.CharField(max_length=150)
    buyer_phone = models.CharField(max_length=15, blank=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("1.00"))
    unit_label = models.CharField(max_length=30, default="kg / head", help_text="e.g. heads, kg, liters, trays")
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default="paid")
    notes = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-sale_date", "-created_at"]

    def __str__(self):
        return f"{self.get_sale_category_display()} - {self.buyer_name} (₹{self.total_amount})"
