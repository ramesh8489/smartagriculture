from django import forms
from .models import IrrigationSchedule, IrrigationLog


class IrrigationScheduleForm(forms.ModelForm):
    class Meta:
        model = IrrigationSchedule
        fields = ["crop_cycle", "method", "frequency_days", "water_required_liters_per_acre",
                  "next_scheduled_date", "is_active"]
        widgets = {"next_scheduled_date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, farmer=None, **kwargs):
        super().__init__(*args, **kwargs)
        if farmer is not None:
            self.fields["crop_cycle"].queryset = farmer.crop_cycles.all()


class IrrigationLogForm(forms.ModelForm):
    class Meta:
        model = IrrigationLog
        fields = ["irrigated_on", "water_used_liters", "duration_minutes", "notes"]
        widgets = {"irrigated_on": forms.DateInput(attrs={"type": "date"})}
