from datetime import date
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, TemplateView

from apps.farmers.models import log_activity
from apps.farmers.permissions import FarmerOwnershipMixin, get_client_ip
from .forms import LivestockGroupForm, DailyYieldLogForm, VaccinationScheduleForm
from .models import LivestockGroup, DailyYieldLog, VaccinationSchedule


class LivestockHubView(LoginRequiredMixin, FarmerOwnershipMixin, TemplateView):
    template_name = "livestock/hub.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        groups = self.filter_by_owner(LivestockGroup.objects.select_related("farm"))
        yield_logs = self.filter_by_owner(DailyYieldLog.objects.select_related("group"))
        vaccinations = self.filter_by_owner(VaccinationSchedule.objects.select_related("group"))

        total_animals = groups.aggregate(total=Sum("count"))["total"] or 0
        milk_liters = (
            yield_logs.filter(yield_type="milk_liters").aggregate(total=Sum("quantity"))["total"]
            or Decimal("0")
        )
        eggs_count = (
            yield_logs.filter(yield_type="eggs_count").aggregate(total=Sum("quantity"))["total"]
            or Decimal("0")
        )
        total_revenue = yield_logs.aggregate(total=Sum("revenue_amount"))["total"] or Decimal("0")
        feed_cost = yield_logs.aggregate(total=Sum("feed_cost"))["total"] or Decimal("0")
        vet_cost = vaccinations.aggregate(total=Sum("cost"))["total"] or Decimal("0")
        pending_vaccines = vaccinations.filter(is_completed=False)

        ctx.update({
            "groups": groups,
            "yield_logs": yield_logs[:15],
            "vaccinations": vaccinations[:15],
            "total_animals": total_animals,
            "milk_liters": milk_liters,
            "eggs_count": eggs_count,
            "total_revenue": total_revenue,
            "total_costs": feed_cost + vet_cost,
            "pending_vaccines_count": pending_vaccines.count(),
            "today": date.today(),
        })
        return ctx


class LivestockGroupCreateView(LoginRequiredMixin, CreateView):
    model = LivestockGroup
    form_class = LivestockGroupForm
    template_name = "livestock/form.html"
    success_url = reverse_lazy("livestock:hub")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Add Livestock / Poultry Group"
        return ctx

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "LivestockGroup", self.object.pk, self.object.name, ip_address=get_client_ip(self.request))
        messages.success(self.request, f"Livestock group '{self.object.name}' added.")
        return resp


class LivestockGroupDeleteView(LoginRequiredMixin, FarmerOwnershipMixin, DeleteView):
    model = LivestockGroup
    template_name = "livestock/confirm_delete.html"
    success_url = reverse_lazy("livestock:hub")

    def get_queryset(self):
        return self.filter_by_owner(LivestockGroup.objects.all())


class DailyYieldLogCreateView(LoginRequiredMixin, CreateView):
    model = DailyYieldLog
    form_class = DailyYieldLogForm
    template_name = "livestock/form.html"
    success_url = reverse_lazy("livestock:hub")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Log Milk / Egg Yield & Feed Cost"
        return ctx

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "DailyYieldLog", self.object.pk, self.object.group.name, ip_address=get_client_ip(self.request))
        messages.success(self.request, "Daily yield & feed log recorded.")
        return resp


class VaccinationCreateView(LoginRequiredMixin, CreateView):
    model = VaccinationSchedule
    form_class = VaccinationScheduleForm
    template_name = "livestock/form.html"
    success_url = reverse_lazy("livestock:hub")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Schedule Vaccination / Health Check"
        return ctx

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "VaccinationSchedule", self.object.pk, self.object.vaccine_name, ip_address=get_client_ip(self.request))
        messages.success(self.request, f"Vaccination '{self.object.vaccine_name}' scheduled.")
        return resp


class VaccinationCompleteView(LoginRequiredMixin, FarmerOwnershipMixin, View):
    def post(self, request, pk):
        sched = get_object_or_404(self.filter_by_owner(VaccinationSchedule.objects.all()), pk=pk)
        sched.is_completed = True
        if not sched.administered_date:
            sched.administered_date = date.today()
        sched.save(update_fields=["is_completed", "administered_date"])
        log_activity(request.user, "UPDATE", "VaccinationSchedule", sched.pk, sched.vaccine_name, details="Marked completed", ip_address=get_client_ip(request))
        messages.success(request, f"Marked '{sched.vaccine_name}' as completed.")
        return redirect("livestock:hub")
