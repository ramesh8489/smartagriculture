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
        "gestation_days": 280,
        "benchmark_tip": "Gestation ~280 days • Target Fat 4.0%–5.0% • Dry off 60 days before calving",
        "housing_label": "Dairy Barn / Shed",
        "common_vaccines": "FMD, Brucellosis, HS, BQ",
        "categories": [
            ("Milking / Dairy Cow", "பால் கறவைப் பசு", "Active lactating cows producing daily A1/A2 milk"),
            ("Dry / Pregnant Cow", "சினைப் பசு", "Gestating cows in pre-calving nutrition care"),
            ("Heifer / Calf", "கன்று / கிடாரி", "Growing calves and replacement heifers"),
            ("Native A2 Dairy", "நாட்டுப் பசு (A2)", "Indigenous breeds like Kangeyam, Gir, Sahiwal"),
            ("Crossbred High-Yield", "கலப்பினப் பசு", "HF & Jersey crossbred commercial dairy cows"),
            ("Breeding Bull / Ox", "காளை / எருது", "Stud bulls and draught farm oxen"),
        ],
        "breeds": [
            "Kangeyam (Native TN)",
            "Umblachery (Native TN)",
            "Bargur (Native TN)",
            "Pulikulam (Native TN)",
            "Gir",
            "Sahiwal",
            "Red Sindhi",
            "Tharparkar",
            "Holstein Friesian (HF)",
            "Jersey",
            "HF / Jersey Crossbreed",
        ],
    },
    "buffalo": {
        "label": "Buffalo",
        "tamil": "எருமை",
        "icon": "bi-water",
        "color": "primary",
        "badge": "High-Fat Dairy",
        "default_yield": "milk_liters",
        "birth_label": "Calving",
        "gestation_days": 310,
        "benchmark_tip": "Gestation ~310 days • High Fat 6.5%–8.0% • Needs wallowing / cooling mist in summer",
        "housing_label": "Buffalo Shed",
        "common_vaccines": "FMD, HS, Anthrax",
        "categories": [
            ("Milking Buffalo", "பால் எருமை", "High-fat dairy buffaloes in active lactation"),
            ("Pregnant / Dry Buffalo", "சினை எருமை", "Gestating buffaloes needing mineral mixture"),
            ("Heifer / Calf", "எருமைக் கன்று", "Young calves & replacement heifers"),
            ("Breeding Bull", "எருமைக் காளை", "Breeding murrah / native bulls"),
        ],
        "breeds": [
            "Murrah",
            "Toda (Nilgiris Native)",
            "Surti",
            "Jaffarabadi",
            "Mehsana",
            "Banni",
            "Graded Local Buffalo",
        ],
    },
    "goat": {
        "label": "Goat",
        "tamil": "வெள்ளாடு",
        "icon": "bi-award",
        "color": "warning",
        "badge": "Meat & Milk",
        "default_yield": "meat_live_weight_kg",
        "birth_label": "Kidding",
        "gestation_days": 150,
        "benchmark_tip": "Gestation ~150 days • Twin/triplet kidding common • Stall-fed elevated slatted shed ideal",
        "housing_label": "Goat Pen / Stall",
        "common_vaccines": "PPR, ET, FMD, Goat Pox",
        "categories": [
            ("Doe / Breeding Female", "பெட்டை ஆடு", "Adult breeding females for kidding & milk"),
            ("Buck / Stud Male", "கிடா / பொலி ஆடு", "Selected breeding bucks"),
            ("Growing Kids", "ஆட்டுக்குட்டிகள்", "Weaned kids 0–6 months growth tracking"),
            ("Stall-Fed Fattening", "கொட்டில் வளர்ப்பு", "Intensive meat-weight gain batch"),
            ("Dairy Goat", "பால் ஆடு", "High-milk goat lines (Jamunapari / Tellicherry)"),
        ],
        "breeds": [
            "Tellicherry (Thalassery)",
            "Kanni Adu (Native TN)",
            "Kodi Adu (Native TN)",
            "Salem Black (Native TN)",
            "Boer",
            "Jamunapari",
            "Sirohi",
            "Barbari",
            "Osmanabadi",
        ],
    },
    "sheep": {
        "label": "Sheep",
        "tamil": "செம்மறியாடு",
        "icon": "bi-cloud",
        "color": "info",
        "badge": "Meat & Wool",
        "default_yield": "meat_live_weight_kg",
        "birth_label": "Lambing",
        "gestation_days": 148,
        "benchmark_tip": "Gestation ~148 days • Regular deworming before & after monsoon improves weight gain",
        "housing_label": "Sheep Fold / Pen",
        "common_vaccines": "ET, PPR, Sheep Pox",
        "categories": [
            ("Ewe / Breeding Flock", "பெட்டை செம்மறி", "Breeding ewes for lambing"),
            ("Ram / Stud Male", "கடா / பொலி செம்மறி", "Breeding rams"),
            ("Lambs / Fattening", "செம்மறி குட்டிகள்", "Growing lambs for meat market"),
            ("Wool & Grazing Flock", "கம்பளி & மேய்ச்சல்", "Open-grazing wool/meat flocks"),
        ],
        "breeds": [
            "Mecheri (Native TN)",
            "Vembur (Native TN)",
            "Kilakarsal (Native TN)",
            "Ramnad White (Native TN)",
            "Madras Red (Native TN)",
            "Nilgiri",
            "Nellore",
        ],
    },
    "hen": {
        "label": "Hen / Poultry",
        "tamil": "கோழிப் பண்ணை",
        "icon": "bi-egg",
        "color": "danger",
        "badge": "Layers & Broilers",
        "default_yield": "eggs_count",
        "birth_label": "Hatching",
        "gestation_days": 21,
        "benchmark_tip": "Incubation 21 days • Layers need 16h light • Ranikhet (RD) F1/Lasota vaccination essential",
        "housing_label": "Poultry Coop / Shed",
        "common_vaccines": "Ranikhet (RD), IBD, Marek's, Fowl Pox",
        "categories": [
            ("Country Chicken / Nattu Kozhi", "நாட்டுக்கோழி", "Free-range / semi-intensive indigenous birds"),
            ("Egg Layers", "முட்டைக் கோழி", "Commercial & backyard egg-laying flocks"),
            ("Broiler / Meat", "கறிக்கோழி (பிராய்லர்)", "Fast-growing meat birds (35–45 day cycle)"),
            ("Day-Old Chicks / Brooder", "கோழிக்குஞ்சுகள்", "Temperature-controlled brooder batch (0–4 wks)"),
            ("Parent / Breeding Flock", "பெருங்கோழி / சேவல்", "Roosters & hens for fertile hatching eggs"),
            ("Kadaknath / Specialty", "கருங்கோழி / சிறப்பு", "High-value specialty poultry breeds"),
        ],
        "breeds": [
            "Aseel / Peruvidai (Nattu Kozhi)",
            "Siruvidai (Nattu Kozhi)",
            "Kadaknath (Black Meat)",
            "Giriraja",
            "Gramapriya",
            "Vanaraja",
            "Rhode Island Red (RIR)",
            "White Leghorn (Layer)",
            "Cobb / Ross Broiler",
        ],
    },
    "pig": {
        "label": "Pig / Swine",
        "tamil": "பன்றி வளர்ப்பு",
        "icon": "bi-piggy-bank",
        "color": "secondary",
        "badge": "Swine & Breeding",
        "default_yield": "meat_live_weight_kg",
        "birth_label": "Farrowing",
        "gestation_days": 114,
        "benchmark_tip": "Gestation 114 days (3m 3w 3d) • Avg litter 8–12 piglets • Iron injection on Day 3 & 14",
        "housing_label": "Pigsty / Pen",
        "common_vaccines": "Classical Swine Fever (CSF), FMD",
        "categories": [
            ("Breeding Sow / Gilt", "பெட்டை பன்றி", "Farrowing & nursing mother sows"),
            ("Boar / Stud Male", "ஆண் பன்றி", "Breeding boars"),
            ("Piglets / Weaners", "பன்றிக் குட்டிகள்", "Creep-fed nursing & weaned piglets (0–8 wks)"),
            ("Grower / Finisher", "வளர்ப்பு பன்றி", "Fattening pens targeting 80–100 kg live weight"),
        ],
        "breeds": [
            "Large White Yorkshire",
            "Landrace",
            "Hampshire",
            "Duroc",
            "Ghungroo (Indigenous)",
            "Tamworth Cross",
        ],
    },
    "duck": {
        "label": "Duck / Other",
        "tamil": "வாத்து / பிற",
        "icon": "bi-feather",
        "color": "dark",
        "badge": "Eggs & Specialty",
        "default_yield": "eggs_count",
        "birth_label": "Hatching",
        "gestation_days": 28,
        "benchmark_tip": "Incubation 28 days (Muscovy 35d) • Paddy-field foraging cuts feed cost by 40%",
        "housing_label": "Duck Pond / Pen",
        "common_vaccines": "Duck Plague, Duck Cholera",
        "categories": [
            ("Layer Ducks", "முட்டை வாத்து", "High-laying Khaki Campbell / Runner flocks"),
            ("Meat Ducks", "கறி வாத்து", "Fast-growing Pekin / Muscovy batches"),
            ("Ducklings", "வாத்துக் குஞ்சுகள்", "Brooder ducklings (0–4 weeks)"),
            ("Paddy-Field Free-Range", "வயல்வெளி மேய்ச்சல்", "Pest & weed control foraging flocks"),
        ],
        "breeds": [
            "Khaki Campbell",
            "Indian Runner",
            "Muscovy",
            "White Pekin",
            "Vigova Super M",
            "Local Desi Duck",
        ],
    },
    "fish": {
        "label": "Fish / Aquaculture",
        "tamil": "மீன் வளர்ப்பு",
        "icon": "bi-tsunami",
        "color": "info",
        "badge": "Pond & Biofloc",
        "default_yield": "fish_harvest_kg",
        "birth_label": "Spawning / Stocking",
        "gestation_days": 180,
        "benchmark_tip": "DO > 5 mg/L • Water pH 7.0–8.5 • Ammonia < 0.05 ppm • Harvest cycle 5–7 months",
        "housing_label": "Fish Pond / Biofloc Tank",
        "common_vaccines": "Probiotics, Pond Lime / Zeolite, KMnO4 Dip",
        "categories": [
            ("Freshwater Carp Culture", "நன்னீர் கெண்டை மீன்", "Rohu, Catla & Mrigal polyculture in farm ponds"),
            ("Biofloc / Tank Farming", "பயோஃப்ளாக் தொட்டி", "High-density GIFT Tilapia & Pangasius tanks"),
            ("Murrel / Viral Fish", "விரால் மீன்", "High-value striped murrel (Channa striata) ponds"),
            ("Fingerlings / Hatchery", "மீன் குஞ்சுகள்", "Fry & fingerling nursery rearing ponds"),
            ("Ornamental Fish", "அலங்கார மீன்", "Koi, Goldfish, Guppy & Molly breeding tanks"),
            ("Prawn / Shrimp Culture", "இறால் வளர்ப்பு", "Freshwater Scampi & Vannamei aquaculture"),
        ],
        "breeds": [
            "Rohu",
            "Catla",
            "Mrigal",
            "GIFT Tilapia",
            "Striped Murrel (Viral)",
            "Pangasius (Catfish)",
            "Common Carp",
            "Silver / Grass Carp",
            "Freshwater Prawn (Scampi)",
            "Ornamental Koi / Goldfish",
        ],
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
        ("fish", "Fish / Aquaculture"),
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
    sub_category = models.CharField(max_length=100, blank=True, help_text="e.g. Milking Cow, Egg Layers, Broiler, Piglets")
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
        ("aquaculture", "Aquaculture / Fish Grow-out"),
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
    sub_category = models.CharField(max_length=100, blank=True)
    breed = models.CharField(max_length=100, blank=True)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, default="female")
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES, default="dairy")
    date_of_birth = models.DateField(null=True, blank=True)
    age_months = models.PositiveIntegerField(null=True, blank=True)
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
        ("fish_harvest_kg", "Fish / Prawn Harvest (kg)"),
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
        ("fish", "Fish / Fingerlings / Prawn Sale"),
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
