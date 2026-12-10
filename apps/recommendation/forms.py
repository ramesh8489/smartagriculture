from django import forms
from apps.farmers.models import Farm


class RecommendationForm(forms.Form):
    farm = forms.ModelChoiceField(queryset=Farm.objects.none(), required=False,
                                   help_text="Optional — auto-fills soil type from your farm")
    soil_type = forms.ChoiceField(choices=Farm.SOIL_CHOICES)
    season = forms.ChoiceField(choices=[("", "Any"), ("Kharif", "Kharif"), ("Rabi", "Rabi"), ("Zaid", "Zaid")], required=False)
    rainfall_mm = forms.IntegerField(required=False, help_text="Expected/average rainfall in mm (optional)")

    def __init__(self, *args, farmer=None, **kwargs):
        super().__init__(*args, **kwargs)
        if farmer is not None:
            self.fields["farm"].queryset = farmer.farms.all()
