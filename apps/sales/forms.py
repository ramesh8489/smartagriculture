from decimal import Decimal
from django import forms
from django.db.models import Q
from apps.crops.models import Crop, CropCycle
from apps.analytics.models import Expense
from .models import Sale, Buyer


class BuyerForm(forms.ModelForm):
    """Customer / Buyer contact form."""

    class Meta:
        model = Buyer
        fields = ["name", "phone_number", "email", "company_name", "gst_number", "address"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Customer / Merchant name"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "Mobile number"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "Email address"}),
            "company_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Trading firm / Wholesale yard"}),
            "gst_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "GSTIN (optional)"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 2, "placeholder": "Address / Mandi yard location"}),
        }


# CustomerForm alias
CustomerForm = BuyerForm


class SaleForm(forms.ModelForm):
    """Harvest crop sale entry form with unit price and discount controls."""

    class Meta:
        model = Sale
        fields = [
            "buyer",
            "crop",
            "crop_cycle",
            "quantity_kg",
            "price_per_kg",
            "discount_amount",
            "amount_paid",
            "sale_date",
            "notes",
        ]
        widgets = {
            "buyer": forms.Select(attrs={"class": "form-select"}),
            "crop": forms.Select(attrs={"class": "form-select"}),
            "crop_cycle": forms.Select(attrs={"class": "form-select"}),
            "quantity_kg": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "placeholder": "Weight in kg"}),
            "price_per_kg": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "placeholder": "Price per kg (₹)"}),
            "discount_amount": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "placeholder": "0.00"}),
            "amount_paid": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "placeholder": "0.00"}),
            "sale_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2, "placeholder": "Transaction notes..."}),
        }
        help_texts = {
            "quantity_kg": "Enter harvested crop quantity sold in kilograms.",
            "price_per_kg": "Selling rate per kilogram in INR.",
            "amount_paid": "Advance or cash amount received so far from the buyer.",
        }

    def __init__(self, *args, farmer=None, **kwargs):
        super().__init__(*args, **kwargs)
        if farmer is not None:
            # Multi-tenant isolation: Only farmer's buyers or general merchants
            self.fields["buyer"].queryset = Buyer.objects.filter(
                Q(farmer=farmer) | Q(farmer__isnull=True)
            ).order_by("name")
            self.fields["crop_cycle"].queryset = farmer.crop_cycles.select_related("crop", "farm").order_by("-planned_sowing_date")
            self.fields["crop_cycle"].required = False
            self.fields["crop_cycle"].empty_label = "— Optional: Link to Planting Cycle —"

    def clean(self):
        cleaned_data = super().clean()
        qty = cleaned_data.get("quantity_kg")
        price = cleaned_data.get("price_per_kg")
        disc = cleaned_data.get("discount_amount") or Decimal("0.00")
        paid = cleaned_data.get("amount_paid") or Decimal("0.00")

        if qty and price:
            subtotal = qty * price
            if disc > subtotal:
                self.add_error("discount_amount", f"Discount cannot exceed subtotal (₹{subtotal:.2f}).")
            total = max(Decimal("0.00"), subtotal - disc)
            if paid > total:
                self.add_error("amount_paid", f"Amount paid (₹{paid:.2f}) cannot exceed total invoice amount (₹{total:.2f}).")

        return cleaned_data


class FarmExpenseForm(forms.ModelForm):
    """Farm expense recording form (seeds, fertilizer, labour, transport, etc.)."""

    class Meta:
        model = Expense
        fields = ["crop", "crop_cycle", "category", "amount", "date", "notes"]
        widgets = {
            "crop": forms.Select(attrs={"class": "form-select"}),
            "crop_cycle": forms.Select(attrs={"class": "form-select"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "amount": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "placeholder": "Cost in ₹"}),
            "date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "notes": forms.TextInput(attrs={"class": "form-control", "placeholder": "Vendor, receipt number, quantity details..."}),
        }

    def __init__(self, *args, farmer=None, **kwargs):
        super().__init__(*args, **kwargs)
        if farmer is not None:
            self.fields["crop_cycle"].queryset = farmer.crop_cycles.select_related("crop", "farm").order_by("-planned_sowing_date")
            self.fields["crop_cycle"].required = False
            self.fields["crop_cycle"].empty_label = "— General Farm Expense / Not linked to cycle —"
            self.fields["crop"].required = False
            self.fields["crop"].empty_label = "— Any Crop / General Overhead —"


class FinancialFilterForm(forms.Form):
    """Filter form for Business P&L statement."""

    crop = forms.ModelChoiceField(
        queryset=Crop.objects.all().order_by("name"),
        required=False,
        empty_label="All Crops",
        widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
    )
    start_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"class": "form-control form-control-sm", "type": "date"}),
    )
    end_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"class": "form-control form-control-sm", "type": "date"}),
    )
