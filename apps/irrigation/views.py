from datetime import date
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db.models import Sum, Avg
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, View

from apps.weather.services import get_smart_irrigation_advisory
from .models import IrrigationSchedule, IrrigationLog
from .forms import IrrigationScheduleForm, IrrigationLogForm


class ScheduleListView(LoginRequiredMixin, ListView):
    """List of all active irrigation schedules linked with live weather advisory."""

    model = IrrigationSchedule
    template_name = "irrigation/schedule_list.html"
    context_object_name = "schedules"

    def get_queryset(self):
        return (
            IrrigationSchedule.objects.filter(crop_cycle__farmer=self.request.user)
            .select_related("crop_cycle__crop", "crop_cycle__farm")
            .order_by("next_scheduled_date")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        farmer = self.request.user
        schedules = list(ctx["schedules"])

        today = date.today()
        # Enrich each schedule with weather-linked advisory and due-status
        enriched = []
        for s in schedules:
            advisory = get_smart_irrigation_advisory(s.crop_cycle.farm)
            days_diff = (s.next_scheduled_date - today).days
            if days_diff < 0:
                due_badge = f"Overdue by {abs(days_diff)}d"
                due_class = "danger"
            elif days_diff == 0:
                due_badge = "Due Today"
                due_class = "warning"
            elif days_diff <= 3:
                due_badge = f"Due in {days_diff}d"
                due_class = "info"
            else:
                due_badge = f"{s.next_scheduled_date.strftime('%b %d')}"
                due_class = "secondary"

            enriched.append({
                "schedule": s,
                "advisory": advisory,
                "due_badge": due_badge,
                "due_class": due_class,
            })

        logs_qs = IrrigationLog.objects.filter(schedule__crop_cycle__farmer=farmer)
        total_water_liters = logs_qs.aggregate(total=Sum("water_used_liters"))["total"] or 0

        ctx["enriched_schedules"] = enriched
        ctx["total_schedules"] = len(schedules)
        ctx["active_count"] = sum(1 for s in schedules if s.is_active)
        ctx["total_water_liters"] = total_water_liters
        return ctx


class ScheduleCreateView(LoginRequiredMixin, CreateView):
    model = IrrigationSchedule
    form_class = IrrigationScheduleForm
    template_name = "irrigation/schedule_form.html"
    success_url = reverse_lazy("irrigation:schedule_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, "Irrigation schedule created successfully.")
        return super().form_valid(form)


class ScheduleUpdateView(LoginRequiredMixin, UpdateView):
    model = IrrigationSchedule
    form_class = IrrigationScheduleForm
    template_name = "irrigation/schedule_form.html"
    success_url = reverse_lazy("irrigation:schedule_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def get_queryset(self):
        return IrrigationSchedule.objects.filter(crop_cycle__farmer=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Irrigation schedule updated.")
        return super().form_valid(form)


class ScheduleDeleteView(LoginRequiredMixin, DeleteView):
    model = IrrigationSchedule
    template_name = "irrigation/schedule_confirm_delete.html"
    success_url = reverse_lazy("irrigation:schedule_list")

    def get_queryset(self):
        return IrrigationSchedule.objects.filter(crop_cycle__farmer=self.request.user)


class LogCreateView(LoginRequiredMixin, View):
    """Log an actual manual irrigation event against a schedule."""

    def post(self, request, schedule_id):
        schedule = get_object_or_404(
            IrrigationSchedule, pk=schedule_id, crop_cycle__farmer=request.user
        )
        form = IrrigationLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.schedule = schedule
            log.save()

            # Advance next_scheduled_date automatically
            schedule.next_scheduled_date = log.irrigated_on + date.resolution * schedule.frequency_days
            schedule.save()

            messages.success(
                request,
                f"Irrigation logged: {log.water_used_liters}L on {log.irrigated_on}. Next schedule updated to {schedule.next_scheduled_date}."
            )
        else:
            messages.error(request, "Could not save irrigation log — please verify the input values.")
        return redirect(reverse("irrigation:schedule_list"))


class HistoryListView(LoginRequiredMixin, ListView):
    """Full manual water usage records and irrigation session history."""

    model = IrrigationLog
    template_name = "irrigation/history.html"
    context_object_name = "logs"
    paginate_by = 15

    def get_queryset(self):
        return (
            IrrigationLog.objects.filter(schedule__crop_cycle__farmer=self.request.user)
            .select_related("schedule__crop_cycle__crop", "schedule__crop_cycle__farm")
            .order_by("-irrigated_on")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        all_logs = IrrigationLog.objects.filter(schedule__crop_cycle__farmer=self.request.user)

        ctx["total_water_liters"] = all_logs.aggregate(total=Sum("water_used_liters"))["total"] or 0
        ctx["avg_water_liters"] = all_logs.aggregate(avg=Avg("water_used_liters"))["avg"] or 0
        ctx["total_sessions"] = all_logs.count()
        return ctx
