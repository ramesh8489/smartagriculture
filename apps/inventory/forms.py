from datetime import date
from decimal import Decimal
from django import forms
from django.core.exceptions import ValidationError
from django.db.models import Q

from apps.crops.models import Crop, CropCycle
from apps.farmers.models import Farm
from .models import InventoryItem, StockTransaction, Supplier


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = [
            "name",
            "category",
            "contact_person",
            "phone",
            "email",
            "address",
            "gst_number",
            "license_number",
            "payment_terms",
            "notes",
            "is_active",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., Kisan Krishi Kendra"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "contact_person": forms.TextInput(attrs={"class": "form-control", "placeholder": "Contact Name"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "Phone / Mobile"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "supplier@example.com"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 2, "placeholder": "Shop / Office Address"}),
            "gst_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "GSTIN (optional)"}),
            "license_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "Dealer Reg / License No."}),
            "payment_terms": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., Net 30, Cash on Delivery"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class InventoryItemForm(forms.ModelForm):
    class Meta:
        model = InventoryItem
        fields = [
            "name",
            "category",
            "crop",
            "unit",
            "minimum_threshold",
            "reorder_quantity",
            "preferred_supplier",
            "sku",
            "storage_location",
            "unit_cost_estimate",
            "description",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., DAP Fertilizer, HD-2967 Wheat Seed"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "crop": forms.Select(attrs={"class": "form-select"}),
            "unit": forms.Select(attrs={"class": "form-select"}),
            "minimum_threshold": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0"}),
            "reorder_quantity": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0"}),
            "preferred_supplier": forms.Select(attrs={"class": "form-select"}),
            "sku": forms.TextInput(attrs={"class": "form-control", "placeholder": "SKU / Code"}),
            "storage_location": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., Shed 1, Bay A"}),
            "unit_cost_estimate": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        farmer = kwargs.pop("farmer", None)
        super().__init__(*args, **kwargs)
        if farmer:
            self.fields["preferred_supplier"].queryset = Supplier.objects.filter(
                Q(farmer=farmer) | Q(farmer__isnull=True), is_active=True
            ).order_by("name")
        self.fields["crop"].empty_label = "General / Any Crop"
        self.fields["preferred_supplier"].empty_label = "None / Select Supplier"


class StockPurchaseForm(forms.ModelForm):
    """Form to record inward inventory purchases with expense integration."""

    class Meta:
        model = StockTransaction
        fields = [
            "item",
            "supplier",
            "quantity",
            "unit_price",
            "date",
            "invoice_number",
            "batch_number",
            "expiry_date",
            "crop",
            "crop_cycle",
            "purpose",
            "auto_record_expense",
            "notes",
        ]
        widgets = {
            "item": forms.Select(attrs={"class": "form-select", "id": "id_purchase_item"}),
            "supplier": forms.Select(attrs={"class": "form-select"}),
            "quantity": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0.01"}),
            "unit_price": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0"}),
            "date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "invoice_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "Bill / Receipt #"}),
            "batch_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "Mfg Batch #"}),
            "expiry_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "crop": forms.Select(attrs={"class": "form-select"}),
            "crop_cycle": forms.Select(attrs={"class": "form-select"}),
            "purpose": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., Seasonal sowing stock"}),
            "auto_record_expense": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        farmer = kwargs.pop("farmer", None)
        selected_item_id = kwargs.pop("item_id", None)
        super().__init__(*args, **kwargs)

        if not self.initial.get("date"):
            self.initial["date"] = date.today().isoformat()
        self.initial["auto_record_expense"] = True

        if farmer:
            self.fields["item"].queryset = InventoryItem.objects.filter(farmer=farmer).order_by("category", "name")
            self.fields["supplier"].queryset = Supplier.objects.filter(
                Q(farmer=farmer) | Q(farmer__isnull=True), is_active=True
            ).order_by("name")
            self.fields["crop_cycle"].queryset = CropCycle.objects.filter(farmer=farmer).order_by("-planned_sowing_date")

        self.fields["crop"].empty_label = "General / No Specific Crop"
        self.fields["crop_cycle"].empty_label = "No Specific Planting Cycle"
        self.fields["supplier"].empty_label = "Select Supplier"

        if selected_item_id:
            self.initial["item"] = selected_item_id


class StockIssueForm(forms.ModelForm):
    """Form to issue inventory to the field with crop cycle linkage."""

    class Meta:
        model = StockTransaction
        fields = [
            "item",
            "quantity",
            "date",
            "farm",
            "crop",
            "crop_cycle",
            "purpose",
            "notes",
        ]
        widgets = {
            "item": forms.Select(attrs={"class": "form-select", "id": "id_issue_item"}),
            "quantity": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0.01"}),
            "date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "farm": forms.Select(attrs={"class": "form-select"}),
            "crop": forms.Select(attrs={"class": "form-select"}),
            "crop_cycle": forms.Select(attrs={"class": "form-select"}),
            "purpose": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., Basal dose for Plot 2, Pest spray"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        farmer = kwargs.pop("farmer", None)
        selected_item_id = kwargs.pop("item_id", None)
        super().__init__(*args, **kwargs)

        if not self.initial.get("date"):
            self.initial["date"] = date.today().isoformat()

        if farmer:
            self.farmer = farmer
            self.fields["item"].queryset = InventoryItem.objects.filter(farmer=farmer).order_by("category", "name")
            self.fields["farm"].queryset = Farm.objects.filter(farmer=farmer).order_by("name")
            self.fields["crop_cycle"].queryset = CropCycle.objects.filter(farmer=farmer).order_by("-planned_sowing_date")

        self.fields["farm"].empty_label = "Select Farm / Field (Optional)"
        self.fields["crop"].empty_label = "Select Crop (Optional)"
        self.fields["crop_cycle"].empty_label = "Select Active Crop Cycle (Optional)"

        if selected_item_id:
            self.initial["item"] = selected_item_id

    def clean(self):
        cleaned_data = super().clean()
        item = cleaned_data.get("item")
        quantity = cleaned_data.get("quantity")

        if item and quantity:
            current_stock = item.calculate_stock()
            if quantity > current_stock:
                raise ValidationError({
                    "quantity": (
                        f"Cannot issue {quantity} {item.unit}. "
                        f"Only {current_stock} {item.unit} available in stock. "
                        "Overdrafts and negative stock are strictly prevented."
                    )
                })
        return cleaned_data


class StockAdjustmentForm(forms.ModelForm):
    """Form to record spoilage/waste or audit adjustments."""

    class Meta:
        model = StockTransaction
        fields = [
            "item",
            "transaction_type",
            "quantity",
            "date",
            "batch_number",
            "purpose",
            "notes",
        ]
        widgets = {
            "item": forms.Select(attrs={"class": "form-select"}),
            "transaction_type": forms.Select(attrs={"class": "form-select"}),
            "quantity": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0.01"}),
            "date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "batch_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "Batch #"}),
            "purpose": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., Physical count adjustment, Rodent damage"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        farmer = kwargs.pop("farmer", None)
        selected_item_id = kwargs.pop("item_id", None)
        super().__init__(*args, **kwargs)

        if not self.initial.get("date"):
            self.initial["date"] = date.today().isoformat()

        # Limit transaction type choices to adjustments and waste
        self.fields["transaction_type"].choices = [
            ("waste", "Damage / Spoilage / Expired Discard"),
            ("return", "Return to Supplier"),
            ("adjustment_add", "Audit Adjustment (Surplus +)"),
            ("adjustment_sub", "Audit Adjustment (Shortage -)"),
        ]

        if farmer:
            self.fields["item"].queryset = InventoryItem.objects.filter(farmer=farmer).order_by("category", "name")

        if selected_item_id:
            self.initial["item"] = selected_item_id

    def clean(self):
        cleaned_data = super().clean()
        item = cleaned_data.get("item")
        quantity = cleaned_data.get("quantity")
        tx_type = cleaned_data.get("transaction_type")

        if item and quantity and tx_type in StockTransaction.OUTWARD_TYPES:
            current_stock = item.calculate_stock()
            if quantity > current_stock:
                raise ValidationError({
                    "quantity": (
                        f"Cannot deduct {quantity} {item.unit}. "
                        f"Only {current_stock} {item.unit} available in stock."
                    )
                })
        return cleaned_data
