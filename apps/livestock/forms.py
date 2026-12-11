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
    SPECIES_META,
)


def _style(form):
    for field in form.fields.values():
        if isinstance(field.widget, forms.Select):
            field.widget.attrs["class"] = "form-select"
        elif not isinstance(field.widget, forms.CheckboxInput):
            field.widget.attrs["class"] = "form-control"


class LivestockGroupForm(forms.ModelForm):
    class Meta:
        model = LivestockGroup
        fields = [
            "farm", "animal_type", "name", "breed", "count",
            "shed_location", "housing_capacity", "acquired_date", "health_status", "notes",
        ]
        widgets = {
            "acquired_date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, farmer=None, species=None, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self)
        if farmer is not None:
            self.fields["farm"].queryset = Farm.objects.filter(farmer=farmer)
        self.fields["farm"].required = False
        if species in SPECIES_META and not self.instance.pk:
            self.initial.setdefault("animal_type", species)


class AnimalRecordForm(forms.ModelForm):
    class Meta:
        model = AnimalRecord
        fields = [
            "group", "tag_id", "nickname", "gender", "purpose",
            "date_of_birth", "weight_kg", "purchase_price", "status", "notes",
        ]
        widgets = {
            "date_of_birth": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, farmer=None, species=None, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self)
        if farmer is not None:
            qs = LivestockGroup.objects.filter(farmer=farmer)
            if species in SPECIES_META:
                qs = qs.filter(animal_type=species)
            self.fields["group"].queryset = qs
        if species in ("hen", "duck") and not self.instance.pk:
            self.initial.setdefault("purpose", "layers")
        elif species in ("goat", "sheep", "pig") and not self.instance.pk:
            self.initial.setdefault("purpose", "meat")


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
        elif species in ("goat", "sheep", "pig") and not self.instance.pk:
            self.initial.setdefault("sale_category", "live_animal")
            self.initial.setdefault("unit_label", "heads / kg")
