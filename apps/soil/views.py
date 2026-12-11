from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView

from apps.farmers.models import log_activity
from apps.farmers.permissions import FarmerOwnershipMixin, get_client_ip
from .forms import SoilTestReportForm
from .models import SoilTestReport
from .services import evaluate_soil_report


class SoilReportListView(LoginRequiredMixin, FarmerOwnershipMixin, ListView):
    model = SoilTestReport
    template_name = "soil/report_list.html"
    context_object_name = "reports"

    def get_queryset(self):
        return self.filter_by_owner(
            SoilTestReport.objects.select_related("farm", "farmer", "target_crop")
        )


class SoilReportCreateView(LoginRequiredMixin, CreateView):
    model = SoilTestReport
    form_class = SoilTestReportForm
    template_name = "soil/report_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(
            user=self.request.user,
            action="CREATE",
            model_name="SoilTestReport",
            object_id=self.object.pk,
            object_repr=f"{self.object.farm.name} ({self.object.sample_date})",
            details=f"Logged soil report: pH {self.object.ph_level}, NPK {self.object.nitrogen_kg_ha}/{self.object.phosphorus_kg_ha}/{self.object.potassium_kg_ha}",
            ip_address=get_client_ip(self.request),
        )
        messages.success(self.request, "Soil health report logged and NPK prescription generated.")
        return resp

    def get_success_url(self):
        return reverse_lazy("soil:detail", kwargs={"pk": self.object.pk})


class SoilReportDetailView(LoginRequiredMixin, FarmerOwnershipMixin, DetailView):
    model = SoilTestReport
    template_name = "soil/report_detail.html"
    context_object_name = "report"

    def get_queryset(self):
        return self.filter_by_owner(
            SoilTestReport.objects.select_related("farm", "farmer", "target_crop")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["analysis"] = evaluate_soil_report(self.object)
        return ctx


class SoilReportDeleteView(LoginRequiredMixin, FarmerOwnershipMixin, DeleteView):
    model = SoilTestReport
    template_name = "soil/report_confirm_delete.html"
    success_url = reverse_lazy("soil:list")

    def get_queryset(self):
        return self.filter_by_owner(SoilTestReport.objects.all())
