from django import forms
from apps.crops.models import Crop
from .models import DiseaseScan, Disease
from .validators import validate_leaf_image


class DiseaseScanForm(forms.ModelForm):
    """Secure crop leaf image upload and inspection request form."""

    class Meta:
        model = DiseaseScan
        fields = ["crop_cycle", "image", "symptoms_observed", "notes"]
        widgets = {
            "crop_cycle": forms.Select(attrs={"class": "form-select"}),
            "image": forms.FileInput(attrs={"class": "form-control", "accept": ".jpg,.jpeg,.png,.webp"}),
            "symptoms_observed": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Describe any discoloration, spots, curling, wilting or visible signs on the leaf/plant...",
                }
            ),
            "notes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 2,
                    "placeholder": "Optional field notes (e.g., plot location, variety, recent spray)...",
                }
            ),
        }
        help_texts = {
            "image": "Upload a sharp, well-lit photo of the affected plant leaf. Formats: JPG, PNG, WEBP (Max 5MB).",
            "crop_cycle": "Select the active crop planting cycle to compare with tailored disease profiles.",
        }

    def __init__(self, *args, farmer=None, **kwargs):
        super().__init__(*args, **kwargs)
        if farmer is not None:
            # Multi-tenant isolation: Farmer can only select their own crop cycles
            self.fields["crop_cycle"].queryset = farmer.crop_cycles.select_related("crop", "farm").order_by("-planned_sowing_date")
            self.fields["crop_cycle"].required = False
            self.fields["crop_cycle"].empty_label = "— General / Not linked to a cycle —"

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if image:
            validate_leaf_image(image)
        return image


class DiseaseLibraryFilterForm(forms.Form):
    """Filter and search form for the Disease Knowledge Library."""

    q = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Search disease, symptoms, causes..."}
        ),
    )
    crop = forms.ModelChoiceField(
        queryset=Crop.objects.all().order_by("name"),
        required=False,
        empty_label="All Crops",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    severity = forms.ChoiceField(
        choices=[("", "All Severities")] + Disease.SEVERITY_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )


class DiseaseScanFilterForm(forms.Form):
    """Filter scans history."""

    status = forms.ChoiceField(
        choices=[("", "All Statuses")] + DiseaseScan.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
    )
    severity = forms.ChoiceField(
        choices=[("", "All Severities")] + DiseaseScan.SEVERITY_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
    )
