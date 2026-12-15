from decimal import Decimal
from django import forms
from apps.farmers.models import Farm
from .models import (
    LivestockGroup,
    AnimalRecord,
    DailyYieldLog,
    BreedingRecord,
    VaccinationSchedule,
    LivestockSale,
    GrowOutBatch,
    BatchDailyLog,
    SPECIES_META,
)


def _style(form):
    for field in form.fields.values():
        if isinstance(field.widget, forms.Select):
            field.widget.attrs["class"] = "form-select"
        elif not isinstance(field.widget, forms.CheckboxInput):
            field.widget.attrs["class"] = "form-control"


class LivestockGroupForm(forms.ModelForm):
    sub_category = forms.ChoiceField(required=False, choices=[])
    breed = forms.ChoiceField(required=False, choices=[])

    class Meta:
        model = LivestockGroup
        fields = [
            "farm", "animal_type", "sub_category", "breed", "name", "count",
            "shed_location", "housing_capacity", "acquired_date", "health_status", "notes",
        ]
        widgets = {
            "acquired_date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, farmer=None, species=None, sub_category=None, breed=None, **kwargs):
        super().__init__(*args, **kwargs)
        active_sp = (
            (self.data.get("animal_type") if self.data else None)
            or species
            or (self.instance.animal_type if self.instance.pk else None)
            or "cow"
        )
        cat_choices = [("", "-- Select Category --")]
        breed_choices = [("", "-- Select Breed --")]
        # Include all species choices in form validation while ordering active species first
        if active_sp in SPECIES_META:
            for c_en, c_ta, _ in SPECIES_META[active_sp].get("categories", []):
                cat_choices.append((c_en, f"{c_en} ({c_ta})"))
            for b in SPECIES_META[active_sp].get("breeds", []):
                breed_choices.append((b, b))
        for sp_key, sp_meta in SPECIES_META.items():
            if sp_key == active_sp:
                continue
            for c_en, c_ta, _ in sp_meta.get("categories", []):
                if (c_en, f"{c_en} ({c_ta})") not in cat_choices:
                    cat_choices.append((c_en, f"{c_en} ({c_ta})"))
            for b in sp_meta.get("breeds", []):
                if (b, b) not in breed_choices:
                    breed_choices.append((b, b))
        cat_choices.append(("Other", "Other / Mixed"))
        breed_choices.append(("Mixed / Local", "Mixed / Local"))

        self.fields["sub_category"].choices = cat_choices
        self.fields["breed"].choices = breed_choices
        _style(self)

        if farmer is not None:
            self.fields["farm"].queryset = Farm.objects.filter(farmer=farmer)
        self.fields["farm"].required = False
        if species in SPECIES_META and not self.instance.pk:
            self.initial.setdefault("animal_type", species)
        if sub_category and not self.instance.pk:
            self.initial.setdefault("sub_category", sub_category)
        if breed and not self.instance.pk:
            self.initial.setdefault("breed", breed)


class AnimalRecordForm(forms.ModelForm):
    sub_category = forms.ChoiceField(required=False, choices=[])
    breed = forms.ChoiceField(required=False, choices=[])

    class Meta:
        model = AnimalRecord
        fields = [
            "group", "tag_id", "nickname", "sub_category", "breed",
            "gender", "purpose", "date_of_birth", "age_months",
            "weight_kg", "purchase_price", "status", "notes",
        ]
        widgets = {
            "date_of_birth": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, farmer=None, species=None, sub_category=None, breed=None, **kwargs):
        super().__init__(*args, **kwargs)
        active_sp = species or (self.instance.group.animal_type if self.instance.pk and self.instance.group_id else "cow")
        cat_choices = [("", "-- Select Category --")]
        breed_choices = [("", "-- Select Breed --")]
        for sp_key in ([active_sp] if active_sp in SPECIES_META else []) + [k for k in SPECIES_META if k != active_sp]:
            sp_meta = SPECIES_META[sp_key]
            for c_en, c_ta, _ in sp_meta.get("categories", []):
                if (c_en, f"{c_en} ({c_ta})") not in cat_choices:
                    cat_choices.append((c_en, f"{c_en} ({c_ta})"))
            for b in sp_meta.get("breeds", []):
                if (b, b) not in breed_choices:
                    breed_choices.append((b, b))
        cat_choices.append(("Other", "Other / Mixed"))
        breed_choices.append(("Mixed / Local", "Mixed / Local"))
        self.fields["sub_category"].choices = cat_choices
        self.fields["breed"].choices = breed_choices
        _style(self)

        if farmer is not None:
            qs = LivestockGroup.objects.filter(farmer=farmer)
            if species in SPECIES_META:
                qs = qs.filter(animal_type=species)
            self.fields["group"].queryset = qs
        if species in ("hen", "duck") and not self.instance.pk:
            self.initial.setdefault("purpose", "layers")
        elif species == "fish" and not self.instance.pk:
            self.initial.setdefault("purpose", "aquaculture")
        elif species in ("goat", "sheep", "pig") and not self.instance.pk:
            self.initial.setdefault("purpose", "meat")
        if sub_category and not self.instance.pk:
            self.initial.setdefault("sub_category", sub_category)
        if breed and not self.instance.pk:
            self.initial.setdefault("breed", breed)


class DailyYieldLogForm(forms.ModelForm):
    class Meta:
        model = DailyYieldLog
        fields = [
            "group", "animal", "log_date", "yield_type",
            "morning_qty", "evening_qty", "quantity",
            "fat_pct", "snf_pct",
            "feed_type", "feed_quantity_kg", "feed_cost", "revenue_amount", "notes",
        ]
        widgets = {"log_date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, farmer=None, species=None, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self)
        self.fields["quantity"].required = False
        if farmer is not None:
            grp_qs = LivestockGroup.objects.filter(farmer=farmer)
            ani_qs = AnimalRecord.objects.filter(farmer=farmer)
            if species in SPECIES_META:
                grp_qs = grp_qs.filter(animal_type=species)
                ani_qs = ani_qs.filter(group__animal_type=species)
            self.fields["group"].queryset = grp_qs
            self.fields["animal"].queryset = ani_qs
        self.fields["animal"].required = False
        if species in SPECIES_META and not self.instance.pk:
            self.initial.setdefault("yield_type", SPECIES_META[species]["default_yield"])

    def clean(self):
        cleaned = super().clean()
        qty = cleaned.get("quantity")
        m_qty = cleaned.get("morning_qty") or Decimal("0")
        e_qty = cleaned.get("evening_qty") or Decimal("0")
        if qty is None:
            if m_qty or e_qty:
                cleaned["quantity"] = m_qty + e_qty
            else:
                self.add_error("quantity", "Enter total quantity or morning/evening values.")
        return cleaned


class BreedingRecordForm(forms.ModelForm):
    class Meta:
        model = BreedingRecord
        fields = [
            "group", "animal", "event_type", "service_date",
            "expected_delivery_date", "actual_delivery_date",
            "offspring_count", "sire_details", "status", "notes",
        ]
        widgets = {
            "service_date": forms.DateInput(attrs={"type": "date"}),
            "expected_delivery_date": forms.DateInput(attrs={"type": "date"}),
            "actual_delivery_date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, farmer=None, species=None, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self)
        if farmer is not None:
            grp_qs = LivestockGroup.objects.filter(farmer=farmer)
            ani_qs = AnimalRecord.objects.filter(farmer=farmer)
            if species in SPECIES_META:
                grp_qs = grp_qs.filter(animal_type=species)
                ani_qs = ani_qs.filter(group__animal_type=species)
            self.fields["group"].queryset = grp_qs
            self.fields["animal"].queryset = ani_qs
        self.fields["animal"].required = False


class VaccinationScheduleForm(forms.ModelForm):
    class Meta:
        model = VaccinationSchedule
        fields = [
            "group", "animal", "record_kind", "vaccine_name",
            "diagnosis_or_medicine", "administered_date", "next_due_date",
            "vet_name", "cost", "is_completed", "notes",
        ]
        widgets = {
            "administered_date": forms.DateInput(attrs={"type": "date"}),
            "next_due_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, farmer=None, species=None, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self)
        if farmer is not None:
            grp_qs = LivestockGroup.objects.filter(farmer=farmer)
            ani_qs = AnimalRecord.objects.filter(farmer=farmer)
            if species in SPECIES_META:
                grp_qs = grp_qs.filter(animal_type=species)
                ani_qs = ani_qs.filter(group__animal_type=species)
            self.fields["group"].queryset = grp_qs
            self.fields["animal"].queryset = ani_qs
        self.fields["animal"].required = False


class LivestockSaleForm(forms.ModelForm):
    class Meta:
        model = LivestockSale
        fields = [
            "group", "animal", "sale_date", "sale_category",
            "buyer_name", "buyer_phone", "quantity", "unit_label",
            "total_amount", "payment_status", "notes",
        ]
        widgets = {"sale_date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, farmer=None, species=None, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self)
        if farmer is not None:
            grp_qs = LivestockGroup.objects.filter(farmer=farmer)
            ani_qs = AnimalRecord.objects.filter(farmer=farmer)
            if species in SPECIES_META:
                grp_qs = grp_qs.filter(animal_type=species)
                ani_qs = ani_qs.filter(group__animal_type=species)
            self.fields["group"].queryset = grp_qs
            self.fields["animal"].queryset = ani_qs
        self.fields["animal"].required = False
        if species in ("cow", "buffalo") and not self.instance.pk:
            self.initial.setdefault("sale_category", "milk")
            self.initial.setdefault("unit_label", "liters")
        elif species in ("hen", "duck") and not self.instance.pk:
            self.initial.setdefault("sale_category", "eggs")
            self.initial.setdefault("unit_label", "trays / birds")
        elif species == "fish" and not self.instance.pk:
            self.initial.setdefault("sale_category", "fish")
            self.initial.setdefault("unit_label", "kg / fingerlings")
        elif species in ("goat", "sheep", "pig") and not self.instance.pk:
            self.initial.setdefault("sale_category", "live_animal")
            self.initial.setdefault("unit_label", "heads / kg")


class GrowOutBatchForm(forms.ModelForm):
    class Meta:
        model = GrowOutBatch
        fields = [
            "species", "breed", "group", "batch_name",
            "start_date", "target_days", "initial_count",
            "initial_avg_weight_kg", "initial_purchase_cost", "setup_other_cost", "notes",
        ]
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, farmer=None, species=None, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self)
        if farmer is not None:
            grp_qs = LivestockGroup.objects.filter(farmer=farmer)
            if species in SPECIES_META:
                grp_qs = grp_qs.filter(animal_type=species)
            self.fields["group"].queryset = grp_qs
        self.fields["group"].required = False
        if species in SPECIES_META and not self.instance.pk:
            self.initial.setdefault("species", species)
            if species == "hen":
                self.initial.setdefault("target_days", 45)
                self.initial.setdefault("initial_count", 500)
                self.initial.setdefault("initial_avg_weight_kg", Decimal("0.05"))
            elif species == "fish":
                self.initial.setdefault("target_days", 180)
                self.initial.setdefault("initial_count", 1000)
                self.initial.setdefault("initial_avg_weight_kg", Decimal("0.02"))
            elif species == "pig":
                self.initial.setdefault("target_days", 180)
                self.initial.setdefault("initial_count", 20)
                self.initial.setdefault("initial_avg_weight_kg", Decimal("10.00"))


class BatchDailyLogForm(forms.ModelForm):
    class Meta:
        model = BatchDailyLog
        fields = [
            "log_date", "feed_qty_kg", "feed_cost", "labor_cost",
            "medicine_other_cost", "avg_weight_kg", "total_weight_kg",
            "mortality_count", "partial_sale_revenue", "notes",
        ]
        widgets = {"log_date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self)


class BatchCloseSaleForm(forms.ModelForm):
    class Meta:
        model = GrowOutBatch
        fields = ["final_sale_date", "final_sold_count", "final_total_weight_kg", "final_sale_revenue", "buyer_name", "notes"]
        widgets = {
            "final_sale_date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self)
        self.fields["final_sale_date"].required = True
        self.fields["final_sale_revenue"].required = True
        self.fields["buyer_name"].required = True
