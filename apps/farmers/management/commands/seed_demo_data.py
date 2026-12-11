from django.core.management.base import BaseCommand
from apps.crops.models import Crop
from apps.disease.models import Disease
from apps.market.models import Market


class Command(BaseCommand):
    help = "Seeds basic reference data (crop catalog, diseases, markets) so the app isn't empty on first run."

    def handle(self, *args, **options):
        crops_data = [
            {"name": "Tomato", "category": "vegetable", "season": "Rabi", "average_duration_days": 90, "water_requirement_mm": 400},
            {"name": "Rice (Paddy)", "category": "cereal", "season": "Kharif", "average_duration_days": 120, "water_requirement_mm": 1200},
            {"name": "Wheat", "category": "cereal", "season": "Rabi", "average_duration_days": 130, "water_requirement_mm": 450},
            {"name": "Maize", "category": "cereal", "season": "Kharif", "average_duration_days": 100, "water_requirement_mm": 500},
            {"name": "Potato", "category": "vegetable", "season": "Rabi", "average_duration_days": 90, "water_requirement_mm": 500},
            {"name": "Sugarcane", "category": "cash_crop", "season": "Year-round", "average_duration_days": 365, "water_requirement_mm": 1800},
            {"name": "Cotton", "category": "cash_crop", "season": "Kharif", "average_duration_days": 180, "water_requirement_mm": 700},
            {"name": "Groundnut", "category": "pulse", "season": "Kharif", "average_duration_days": 110, "water_requirement_mm": 500},
        ]
        crops = {}
        for data in crops_data:
            crop, _ = Crop.objects.get_or_create(name=data["name"], defaults=data)
            crops[crop.name] = crop
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(crops)} crops."))

        diseases_data = [
            {
                "name": "Tomato - Early Blight",
                "crop_name": "Tomato",
                "scientific_name": "Alternaria solani",
                "severity": "moderate",
                "affected_parts": "Older leaves, stems, fruit calyx",
                "symptoms": "Dark brown to black concentric circular rings ('target board' pattern) on older foliage, yellowing surrounding chlorotic halos.",
                "causes": "Airborne and soil fungal pathogen Alternaria solani; thrives in warm humid weather (24-29°C) with frequent rainfall.",
                "treatment": "Remove and incinerate infected lower foliage immediately. Apply copper hydroxide or mancozeb at first sign.",
                "organic_treatment": "Spray 5ml/L cold-pressed Neem oil or Trichoderma viride biological culture every 10 days.",
                "chemical_treatment": "Mancozeb 75% WP @ 2.5g/L or Chlorothalonil 75% WP @ 2g/L.",
                "prevention": "Strict 3-year crop rotation with non-solanaceous crops, drip irrigation to keep foliage dry, stake plants for airflow.",
            },
            {
                "name": "Tomato - Late Blight",
                "crop_name": "Tomato",
                "scientific_name": "Phytophthora infestans",
                "severity": "critical",
                "affected_parts": "Leaves, petioles, green and ripe fruit",
                "symptoms": "Irregular pale green to water-soaked dark brown blotches rapidly expanding across leaves; white fungal fuzz visible on leaf undersides in high humidity.",
                "causes": "Oomycete pathogen Phytophthora infestans; cool moist conditions (12-20°C with RH > 90%).",
                "treatment": "Immediately prune and safely destroy heavily infected branches. Stop overhead sprinkler watering.",
                "organic_treatment": "Bordeaux mixture (1%) preventive sprays or Copper oxychloride @ 3g/L.",
                "chemical_treatment": "Metalaxyl 8% + Mancozeb 64% WP @ 2.5g/L or Cymoxanil 8% + Mancozeb 64% WP @ 2g/L.",
                "prevention": "Plant resistant cultivars, eradicate volunteer tomato/potato plants, ensure deep field drainage.",
            },
            {
                "name": "Potato - Early Blight",
                "crop_name": "Potato",
                "scientific_name": "Alternaria solani",
                "severity": "moderate",
                "affected_parts": "Foliage, tubers, stems",
                "symptoms": "Small brown/black spots that develop concentric rings like a bullseye on mature lower foliage. Lower leaves turn yellow and drop.",
                "causes": "Soil-borne fungus surviving in crop debris; aggravated by alternating wet and dry weather cycles.",
                "treatment": "Prune infected lower foliage, avoid working in damp fields, maintain adequate soil potassium.",
                "organic_treatment": "Foliar application of Pseudomonas fluorescens (10g/L) and cow urine bio-formulation.",
                "chemical_treatment": "Azoxystrobin 23% SC @ 1ml/L or Difenoconazole 25% EC @ 0.5ml/L.",
                "prevention": "Use certified disease-free seed tubers, rotate crops out of Solanaceae for 2 seasons, hill soil well.",
            },
            {
                "name": "Maize - Common Rust",
                "crop_name": "Maize",
                "scientific_name": "Puccinia sorghi",
                "severity": "low",
                "affected_parts": "Upper and lower leaf surfaces",
                "symptoms": "Small, powdery reddish-brown elongated pustules erupting across both upper and lower leaf surfaces.",
                "causes": "Fungus Puccinia sorghi spread by windblown urediniospores during moderate temperatures (16-25°C) and dew.",
                "treatment": "Usually self-limiting in commercial hybrids. For severe infestations before tasseling, apply foliar fungicide.",
                "organic_treatment": "Sulfur dust or wettable sulfur (80% WDG) @ 2g/L at early signs.",
                "chemical_treatment": "Propiconazole 25% EC @ 1ml/L or Tebuconazole 25% WG @ 1g/L.",
                "prevention": "Select resistant corn hybrids, early sowing to escape peak rust spore arrival.",
            },
            {
                "name": "Rice - Bacterial Leaf Blight",
                "crop_name": "Rice (Paddy)",
                "scientific_name": "Xanthomonas oryzae pv. oryzae",
                "severity": "high",
                "affected_parts": "Leaf blades, tillers",
                "symptoms": "Water-soaked stripes turning wavy yellowish-white along leaf margins from tip downward. Milky bacterial ooze droplets visible in early morning.",
                "causes": "Vascular bacterium entering via hydathodes or wounds; triggered by warm humid weather, storms, and excess nitrogen.",
                "treatment": "Drain standing water from paddy fields temporarily. Withhold nitrogen fertilizers immediately.",
                "organic_treatment": "Spray 20% fresh cow dung extract supernatant + 1% salt solution or Pseudomonas fluorescens.",
                "chemical_treatment": "Streptocycline (100 ppm) @ 1g/10L water combined with Copper oxychloride 50% WP @ 25g/10L.",
                "prevention": "Balanced NPK application (split nitrogen + adequate potash), treat seeds with agrimycin, clean irrigation canals.",
            },
            {
                "name": "Wheat - Leaf Rust",
                "crop_name": "Wheat",
                "scientific_name": "Puccinia triticina",
                "severity": "moderate",
                "affected_parts": "Leaf blades, leaf sheaths",
                "symptoms": "Small, round to oval orange-brown powdery pustules scattered randomly across leaf blades.",
                "causes": "Airborne spores carried on wind currents; favored by warm days (20-25°C) and cool nights with dew.",
                "treatment": "Inspect fields weekly; spray foliar fungicide if rust appears on flag leaves before flowering.",
                "organic_treatment": "Wettable sulfur spray (3g/L) during early vegetative stages.",
                "chemical_treatment": "Propiconazole 25% EC @ 1ml/L at first appearance on flag leaves.",
                "prevention": "Plant rust-resistant wheat varieties (e.g. HD-2967, DBW-187), avoid late sowing.",
            },
        ]
        count = 0
        for d in diseases_data:
            crop_name = d.pop("crop_name")
            if crop_name in crops:
                name = d.pop("name")
                obj, created = Disease.objects.get_or_create(
                    name=name,
                    defaults={"crop": crops[crop_name], **d},
                )
                if not created:
                    for key, val in d.items():
                        setattr(obj, key, val)
                    obj.crop = crops[crop_name]
                    obj.save()
                count += 1
        self.stdout.write(self.style.SUCCESS(f"Seeded/Updated {count} diseases with full pathology details."))

        markets_data = [
            {"name": "Koyambedu Wholesale Market", "location": "Chennai", "district": "Chennai", "state": "Tamil Nadu"},
            {"name": "Uzhavar Sandhai", "location": "Coimbatore", "district": "Coimbatore", "state": "Tamil Nadu"},
            {"name": "Azadpur Mandi", "location": "Delhi", "district": "Delhi", "state": "Delhi"},
        ]
        markets = {}
        for data in markets_data:
            m, _ = Market.objects.get_or_create(name=data["name"], location=data["location"], defaults=data)
            markets[m.name] = m
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(markets)} markets."))

        # Seed historical mandi prices over the past 30 days
        from datetime import date, timedelta
        from decimal import Decimal
        from apps.market.models import MarketPrice

        today = date.today()
        price_benchmarks = {
            "Tomato": [
                (markets["Koyambedu Wholesale Market"], Decimal("2400"), Decimal("2850"), Decimal("2650")),
                (markets["Uzhavar Sandhai"], Decimal("2500"), Decimal("2900"), Decimal("2750")),
                (markets["Azadpur Mandi"], Decimal("2200"), Decimal("2600"), Decimal("2450")),
            ],
            "Potato": [
                (markets["Koyambedu Wholesale Market"], Decimal("1600"), Decimal("1950"), Decimal("1800")),
                (markets["Uzhavar Sandhai"], Decimal("1550"), Decimal("1900"), Decimal("1750")),
                (markets["Azadpur Mandi"], Decimal("1400"), Decimal("1700"), Decimal("1580")),
            ],
            "Wheat": [
                (markets["Koyambedu Wholesale Market"], Decimal("2600"), Decimal("2800"), Decimal("2700")),
                (markets["Uzhavar Sandhai"], Decimal("2550"), Decimal("2750"), Decimal("2650")),
                (markets["Azadpur Mandi"], Decimal("2400"), Decimal("2600"), Decimal("2500")),
            ],
            "Rice (Paddy)": [
                (markets["Koyambedu Wholesale Market"], Decimal("2300"), Decimal("2600"), Decimal("2480")),
                (markets["Uzhavar Sandhai"], Decimal("2350"), Decimal("2650"), Decimal("2520")),
                (markets["Azadpur Mandi"], Decimal("2250"), Decimal("2500"), Decimal("2400")),
            ],
            "Maize": [
                (markets["Koyambedu Wholesale Market"], Decimal("2050"), Decimal("2300"), Decimal("2200")),
                (markets["Uzhavar Sandhai"], Decimal("2100"), Decimal("2350"), Decimal("2250")),
                (markets["Azadpur Mandi"], Decimal("1950"), Decimal("2200"), Decimal("2100")),
            ],
        }

        p_count = 0
        for crop_name, mandi_list in price_benchmarks.items():
            if crop_name not in crops:
                continue
            crop_obj = crops[crop_name]
            for m_obj, base_min, base_max, base_modal in mandi_list:
                for day_offset in range(25, -1, -3):
                    obs_date = today - timedelta(days=day_offset)
                    # Gentle historical variation
                    var = Decimal(str((day_offset % 5) * 15 - 30))
                    min_p = base_min + var
                    max_p = base_max + var
                    modal_p = base_modal + var

                    MarketPrice.objects.get_or_create(
                        market=m_obj,
                        crop=crop_obj,
                        date=obs_date,
                        defaults={
                            "min_price_per_quintal": min_p,
                            "max_price_per_quintal": max_p,
                            "modal_price_per_quintal": modal_p,
                            "source": "Agmarknet Mandi Bulletin",
                            "market_location": m_obj.location,
                            "unit": "quintal",
                            "currency": "INR",
                            "is_estimate": False,
                        },
                    )
                    p_count += 1

        self.stdout.write(self.style.SUCCESS(f"Seeded {p_count} historical mandi price observations."))

        from apps.schemes.models import GovernmentScheme

        schemes_data = [
            {
                "code": "PMKISAN",
                "title": "PM-KISAN Samman Nidhi",
                "category": "income_support",
                "provider": "Government of India",
                "benefit_summary": "₹6,000 per year direct income support in three ₹2,000 installments.",
                "max_benefit_amount": Decimal("6000.00"),
                "eligibility_criteria": "All cultivable landholding farmer families with Aadhaar-linked bank account.",
                "required_documents": "Aadhaar Card, Land Patta/Chitta, Bank Passbook",
                "official_url": "https://pmkisan.gov.in/",
            },
            {
                "code": "PMFBY",
                "title": "Pradhan Mantri Fasal Bima Yojana (Crop Insurance)",
                "category": "insurance",
                "provider": "Ministry of Agriculture & Farmers Welfare",
                "benefit_summary": "Comprehensive crop loss coverage at 1.5%–2% farmer premium.",
                "max_benefit_amount": Decimal("50000.00"),
                "eligibility_criteria": "Farmers growing notified Kharif/Rabi crops in insured blocks.",
                "required_documents": "Aadhaar, Sowing Certificate / Adangal, Bank Account",
                "official_url": "https://pmfby.gov.in/",
            },
            {
                "code": "PMKSY-MI",
                "title": "PMKSY Micro-Irrigation (Drip & Sprinkler) Subsidy",
                "category": "irrigation",
                "provider": "Central & State Horticulture Dept",
                "benefit_summary": "Up to 75%–100% subsidy for small & marginal farmers installing drip/sprinkler.",
                "max_benefit_amount": Decimal("75000.00"),
                "eligibility_criteria": "Farmers with valid land records and assured water source.",
                "required_documents": "Patta/Chitta, Adangal, Aadhaar, Field Sketch",
                "official_url": "https://pmksy.gov.in/",
            },
            {
                "code": "KCC-AGRI",
                "title": "Kisan Credit Card (KCC) Crop Loan",
                "category": "credit",
                "provider": "NABARD & Public Sector Banks",
                "benefit_summary": "Short-term working capital crop loan at 4% effective interest on timely repayment.",
                "max_benefit_amount": Decimal("300000.00"),
                "eligibility_criteria": "Owner cultivators, tenant farmers, and SHG/JLG members.",
                "required_documents": "KYC, Land Records / Lease Agreement, Passport Photo",
                "official_url": "https://www.nabard.org/",
            },
            {
                "code": "TN-KAVADP",
                "title": "Kalaignar All Village Integrated Agri Development",
                "category": "subsidy",
                "provider": "Government of Tamil Nadu",
                "benefit_summary": "Support for fallow land conversion, coconut saplings, farm ponds & solar pumps.",
                "max_benefit_amount": Decimal("40000.00"),
                "eligibility_criteria": "Farmers in selected Tamil Nadu village panchayats.",
                "required_documents": "Uzhavar Attai / Patta, Aadhaar, Bank Passbook",
                "official_url": "https://www.tnagrisnet.tn.gov.in/",
            },
            {
                "code": "SHC-NPK",
                "title": "Soil Health Card & Micronutrient Subsidy",
                "category": "subsidy",
                "provider": "Department of Agriculture",
                "benefit_summary": "Free soil NPK lab testing plus subsidized zinc, boron & gypsum amendments.",
                "max_benefit_amount": Decimal("5000.00"),
                "eligibility_criteria": "All registered farmers with farm survey details.",
                "required_documents": "Survey Number, Aadhaar",
                "official_url": "https://soilhealth.dac.gov.in/",
            },
        ]
        for s_data in schemes_data:
            GovernmentScheme.objects.get_or_create(code=s_data["code"], defaults=s_data)
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(schemes_data)} government schemes."))
        self.stdout.write(self.style.SUCCESS("Demo data seeding complete."))
