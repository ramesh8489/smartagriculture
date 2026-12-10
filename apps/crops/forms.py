from django import forms
from .models import CropCycle, CultivationTask, CropInputApplication, CropGrowthStage


class CropCycleForm(forms.ModelForm):
    generate_default_stages = forms.BooleanField(
        required=False,
        initial=True,
        label="Generate standard growth stages automatically",
        help_text="Populates germination, vegetative, flowering, and harvest timeline.",
    )

    class Meta:
        model = CropCycle
        fields = [
            "farm", "crop", "area_planted_acres",
            "planned_sowing_date", "actual_sowing_date",
            "expected_harvest_date", "actual_harvest_date",
            "status", "yield_quantity_kg", "notes",
        ]
        widgets = {
            "planned_sowing_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "actual_sowing_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "expected_harvest_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "actual_harvest_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "area_planted_acres": forms.NumberInput(attrs={"step": "0.01", "class": "form-control", "placeholder": "e.g. 5.5"}),
            "yield_quantity_kg": forms.NumberInput(attrs={"step": "0.01", "class": "form-control", "placeholder": "e.g. 1200"}),
            "notes": forms.Textarea(attrs={"rows": 3, "class": "form-control", "placeholder": "Field observations, seed variety, soil condition..."}),
            "farm": forms.Select(attrs={"class": "form-select"}),
            "crop": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, farmer=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.farmer = farmer
        if farmer is not None:
            self.fields["farm"].queryset = farmer.farms.all()
        # On edit, don't show generate_default_stages
        if self.instance and self.instance.pk:
            self.fields.pop("generate_default_stages", None)


class CultivationTaskForm(forms.ModelForm):
    class Meta:
        model = CultivationTask
        fields = ["title", "task_type", "due_date", "priority", "notes"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. First weeding & fertilizer broadcast"}),
            "task_type": forms.Select(attrs={"class": "form-select"}),
            "due_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "priority": forms.Select(attrs={"class": "form-select"}),
            "notes": forms.Textarea(attrs={"rows": 2, "class": "form-control", "placeholder": "Task details or instructions..."}),
        }


class CropInputApplicationForm(forms.ModelForm):
    class Meta:
        model = CropInputApplication
        fields = [
            "application_type", "product_name", "dosage_per_acre",
            "total_quantity", "unit", "application_date",
            "target_purpose", "cost", "notes",
        ]
        widgets = {
            "application_type": forms.Select(attrs={"class": "form-select"}),
            "product_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Urea / NPK 20-20-20 / Neem Oil"}),
            "dosage_per_acre": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. 45 kg/acre"}),
            "total_quantity": forms.NumberInput(attrs={"step": "0.01", "class": "form-control", "placeholder": "e.g. 100"}),
            "unit": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. kg, L, bags"}),
            "application_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "target_purpose": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Basal dressing / Leaf minor control"}),
            "cost": forms.NumberInput(attrs={"step": "0.01", "class": "form-control", "placeholder": "e.g. 1500.00"}),
            "notes": forms.Textarea(attrs={"rows": 2, "class": "form-control", "placeholder": "Application notes..."}),
        }


class CropGrowthStageForm(forms.ModelForm):
    class Meta:
        model = CropGrowthStage
        fields = ["stage_name", "stage_order", "start_date", "estimated_end_date", "actual_end_date", "is_completed", "notes"]
        widgets = {
            "stage_name": forms.TextInput(attrs={"class": "form-control"}),
            "stage_order": forms.NumberInput(attrs={"class": "form-control"}),
            "start_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "estimated_end_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "actual_end_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "is_completed": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "notes": forms.Textarea(attrs={"rows": 2, "class": "form-control"}),
        }
