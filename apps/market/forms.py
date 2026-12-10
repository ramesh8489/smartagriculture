from decimal import Decimal
from django import forms
from apps.crops.models import Crop
from .models import Market, MarketPrice, PriceAlert


class MarketPriceFilterForm(forms.Form):
    """Filter form for Mandi Price observations."""

    crop = forms.ModelChoiceField(
        queryset=Crop.objects.all().order_by("name"),
        required=False,
        empty_label="All Crops",
        widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
    )
    market = forms.ModelChoiceField(
        queryset=Market.objects.all().order_by("name"),
        required=False,
        empty_label="All Mandis",
        widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
    )
    state = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={"class": "form-control form-control-sm", "placeholder": "Filter by state..."}
        ),
    )
    start_date = forms.DateField(
        required=False,
        widget=forms.DateInput(
            attrs={"class": "form-control form-control-sm", "type": "date"}
        ),
    )
    end_date = forms.DateField(
        required=False,
        widget=forms.DateInput(
            attrs={"class": "form-control form-control-sm", "type": "date"}
        ),
    )
    unit_display = forms.ChoiceField(
        choices=[("quintal", "₹ per Quintal (100 kg)"), ("kg", "₹ per Kilogram")],
        required=False,
        initial="quintal",
        widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
    )


class PriceAlertForm(forms.ModelForm):
    """Configurable target-price alert form for farmers."""

    class Meta:
        model = PriceAlert
        fields = ["crop", "market", "condition", "target_price", "unit"]
        widgets = {
            "crop": forms.Select(attrs={"class": "form-select"}),
            "market": forms.Select(attrs={"class": "form-select"}),
            "condition": forms.Select(attrs={"class": "form-select"}),
            "target_price": forms.NumberInput(
                attrs={"class": "form-control", "placeholder": "e.g. 2400.00", "step": "0.01"}
            ),
            "unit": forms.Select(attrs={"class": "form-select"}),
        }
        help_texts = {
            "market": "Leave empty to trigger alert across Any Mandi in the state/country.",
            "target_price": "Enter your target threshold price in selected unit.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["market"].required = False
        self.fields["market"].empty_label = "— Any Mandi / Market Yard —"

    def clean_target_price(self):
        price = self.cleaned_data.get("target_price")
        if price is not None and price <= Decimal("0.00"):
            raise forms.ValidationError("Target price must be greater than zero.")
        return price
