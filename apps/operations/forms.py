from django import forms
from apps.farmers.models import Farm
from .models import FarmWorker, LaborLog, Equipment, EquipmentUsageLog


def _style_form(form):
    for field in form.fields.values():
        if isinstance(field.widget, forms.Select):
            field.widget.attrs["class"] = "form-select"
        elif not isinstance(field.widget, forms.CheckboxInput):
            field.widget.attrs["class"] = "form-control"


class FarmWorkerForm(forms.ModelForm):
    class Meta:
        model = FarmWorker
        fields = ["name", "phone", "skill_type", "daily_wage", "is_active"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style_form(self)


class LaborLogForm(forms.ModelForm):
    class Meta:
        model = LaborLog
        fields = ["worker", "farm", "work_date", "task_description", "attendance", "wage_paid"]
        widgets = {"work_date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, farmer=None, **kwargs):
        super().__init__(*args, **kwargs)
        _style_form(self)
        if farmer is not None:
            self.fields["worker"].queryset = FarmWorker.objects.filter(farmer=farmer, is_active=True)
            self.fields["farm"].queryset = Farm.objects.filter(farmer=farmer)


class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = ["name", "category", "ownership", "hourly_rate", "vendor_name"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style_form(self)


class EquipmentUsageLogForm(forms.ModelForm):
    class Meta:
        model = EquipmentUsageLog
        fields = ["equipment", "farm", "used_date", "hours_used", "fuel_cost", "rental_cost", "notes"]
        widgets = {"used_date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, farmer=None, **kwargs):
        super().__init__(*args, **kwargs)
        _style_form(self)
        if farmer is not None:
            self.fields["equipment"].queryset = Equipment.objects.filter(farmer=farmer)
            self.fields["farm"].queryset = Farm.objects.filter(farmer=farmer)
