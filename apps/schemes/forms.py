from django import forms
from apps.farmers.models import Farm
from .models import GovernmentScheme, SchemeApplication


class GovernmentSchemeForm(forms.ModelForm):
    class Meta:
        model = GovernmentScheme
        fields = [
            "title", "code", "category", "provider", "benefit_summary",
            "max_benefit_amount", "eligibility_criteria", "required_documents",
            "official_url", "deadline", "is_active",
        ]
        widgets = {
            "deadline": forms.DateInput(attrs={"type": "date"}),
            "eligibility_criteria": forms.Textarea(attrs={"rows": 3}),
            "required_documents": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if not isinstance(field.widget, (forms.CheckboxInput, forms.Select)):
                field.widget.attrs["class"] = "form-control"
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"


class SchemeApplicationForm(forms.ModelForm):
    class Meta:
        model = SchemeApplication
        fields = ["farm", "requested_amount", "notes"]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Describe land/crop details or Aadhaar/bank readiness"}),
        }

    def __init__(self, *args, farmer=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["farm"].widget.attrs["class"] = "form-select"
        self.fields["requested_amount"].widget.attrs["class"] = "form-control"
        self.fields["notes"].widget.attrs["class"] = "form-control"
        if farmer is not None:
            self.fields["farm"].queryset = Farm.objects.filter(farmer=farmer)
        self.fields["farm"].required = False
