from django import forms
from apps.farmers.models import Farm
from .models import SoilTestReport


class SoilTestReportForm(forms.ModelForm):
    class Meta:
        model = SoilTestReport
        fields = [
            "farm", "target_crop", "sample_date", "lab_name",
            "ph_level", "nitrogen_kg_ha", "phosphorus_kg_ha", "potassium_kg_ha",
            "organic_carbon_pct", "ec_ds_m", "notes",
        ]
        widgets = {
            "sample_date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, farmer=None, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            else:
                field.widget.attrs["class"] = "form-control"
        if farmer is not None:
            self.fields["farm"].queryset = Farm.objects.filter(farmer=farmer)
