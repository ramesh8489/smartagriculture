from django import forms
from apps.farmers.models import Farm
from .models import HarvestListing, BuyerOrder


class HarvestListingForm(forms.ModelForm):
    class Meta:
        model = HarvestListing
        fields = [
            "crop", "farm", "title", "available_quantity_kg",
            "price_per_kg", "quality_grade", "harvest_date", "location", "description",
        ]
        widgets = {
            "harvest_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, farmer=None, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            else:
                field.widget.attrs["class"] = "form-control"
        if farmer is not None:
            self.fields["farm"].queryset = Farm.objects.filter(farmer=farmer)
        self.fields["farm"].required = False


class BuyerOrderForm(forms.ModelForm):
    class Meta:
        model = BuyerOrder
        fields = ["buyer_name", "buyer_phone", "quantity_kg", "offered_price_per_kg", "delivery_notes"]
        widgets = {"delivery_notes": forms.Textarea(attrs={"rows": 2})}

    def __init__(self, *args, listing=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.listing = listing
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def clean_quantity_kg(self):
        qty = self.cleaned_data["quantity_kg"]
        if qty <= 0:
            raise forms.ValidationError("Quantity must be greater than zero.")
        if self.listing and qty > self.listing.available_quantity_kg:
            raise forms.ValidationError(
                f"Requested quantity exceeds available stock ({self.listing.available_quantity_kg} kg)."
            )
        return qty
