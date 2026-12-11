from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView

from apps.farmers.models import log_activity
from apps.farmers.permissions import FarmerOwnershipMixin, get_client_ip
from .forms import FarmWorkerForm, LaborLogForm, EquipmentForm, EquipmentUsageLogForm
from .models import FarmWorker, LaborLog, Equipment, EquipmentUsageLog


class OperationsHubView(LoginRequiredMixin, FarmerOwnershipMixin, TemplateView):
    template_name = "operations/hub.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        workers = self.filter_by_owner(FarmWorker.objects.all())
        labor_logs = self.filter_by_owner(LaborLog.objects.select_related("worker", "farm"))
        equipment = self.filter_by_owner(Equipment.objects.all())
        equipment_logs = self.filter_by_owner(EquipmentUsageLog.objects.select_related("equipment", "farm"))

        total_wages = labor_logs.aggregate(total=Sum("wage_paid"))["total"] or 0
        fuel_total = equipment_logs.aggregate(total=Sum("fuel_cost"))["total"] or 0
        rental_total = equipment_logs.aggregate(total=Sum("rental_cost"))["total"] or 0

        ctx.update({
            "workers": workers,
            "labor_logs": labor_logs[:15],
            "equipment_list": equipment,
            "equipment_logs": equipment_logs[:15],
            "active_workers_count": workers.filter(is_active=True).count(),
            "total_wages": total_wages,
            "equipment_count": equipment.count(),
            "total_machinery_cost": fuel_total + rental_total,
        })
        return ctx


class FarmWorkerCreateView(LoginRequiredMixin, CreateView):
    model = FarmWorker
    form_class = FarmWorkerForm
    template_name = "operations/form.html"
    success_url = reverse_lazy("operations:hub")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Add Farm Worker"
        return ctx

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "FarmWorker", self.object.pk, self.object.name, ip_address=get_client_ip(self.request))
        messages.success(self.request, f"Worker '{self.object.name}' added.")
        return resp


class LaborLogCreateView(LoginRequiredMixin, CreateView):
    model = LaborLog
    form_class = LaborLogForm
    template_name = "operations/form.html"
    success_url = reverse_lazy("operations:hub")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Log Labor Attendance & Wage"
        return ctx

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "LaborLog", self.object.pk, self.object.worker.name, ip_address=get_client_ip(self.request))
        messages.success(self.request, "Labor attendance & wage recorded.")
        return resp


class EquipmentCreateView(LoginRequiredMixin, CreateView):
    model = Equipment
    form_class = EquipmentForm
    template_name = "operations/form.html"
    success_url = reverse_lazy("operations:hub")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Add Tractor / Equipment"
        return ctx

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "Equipment", self.object.pk, self.object.name, ip_address=get_client_ip(self.request))
        messages.success(self.request, f"Equipment '{self.object.name}' added.")
        return resp


class EquipmentUsageCreateView(LoginRequiredMixin, CreateView):
    model = EquipmentUsageLog
    form_class = EquipmentUsageLogForm
    template_name = "operations/form.html"
    success_url = reverse_lazy("operations:hub")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Log Tractor / Machinery Usage"
        return ctx

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "EquipmentUsageLog", self.object.pk, self.object.equipment.name, ip_address=get_client_ip(self.request))
        messages.success(self.request, "Equipment usage log saved.")
        return resp
