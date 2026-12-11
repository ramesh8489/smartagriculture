from django import forms
from apps.farmers.models import Farm
from .models import LivestockGroup, DailyYieldLog, VaccinationSchedule


def _style(form):
    for field in form.fields.values():
        if isinstance(field.widget, forms.Select):
            field.widget.attrs["class"] = "form-select"
        elif not isinstance(field.widget, forms.CheckboxInput):
            field.widget.attrs["class"] = "form-control"


class LivestockGroupForm(forms.ModelForm):
    class Meta:
        model = LivestockGroup
        fields = ["farm", "name", "animal_type", "breed", "count", "acquired_date", "health_status", "notes"]
        widgets = {
            "acquired_date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, farmer=None, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self)
        if farmer is not None:
            self.fields["farm"].queryset = Farm.objects.filter(farmer=farmer)
        self.fields["farm"].required = False


class DailyYieldLogForm(forms.ModelForm):
    class Meta:
        model = DailyYieldLog
        fields = ["group", "log_date", "yield_type", "quantity", "revenue_amount", "feed_cost", "notes"]
        widgets = {"log_date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, farmer=None, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self)
        if farmer is not None:
            self.fields["group"].queryset = LivestockGroup.objects.filter(farmer=farmer)


class VaccinationScheduleForm(forms.ModelForm):
    class Meta:
        model = VaccinationSchedule
        fields = ["group", "vaccine_name", "administered_date", "next_due_date", "vet_name", "cost", "is_completed", "notes"]
        widgets = {
            "administered_date": forms.DateInput(attrs={"type": "date"}),
            "next_due_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, farmer=None, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self)
        if farmer is not None:
            self.fields["group"].queryset = LivestockGroup.objects.filter(farmer=farmer)
