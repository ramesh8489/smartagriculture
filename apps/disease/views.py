import os
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, DeleteView

from apps.crops.models import Crop
from apps.alerts.models import notify
from .models import Disease, DiseaseScan
from .forms import DiseaseScanForm, DiseaseLibraryFilterForm, DiseaseScanFilterForm
from .services import get_prediction_service


class DiseaseLibraryView(ListView):
    """Catalog of crop diseases with search, crop filtering and treatment details."""

    model = Disease
    template_name = "disease/library.html"
    context_object_name = "diseases"
    paginate_by = 12

    def get_queryset(self):
        qs = Disease.objects.select_related("crop").all()
        q = self.request.GET.get("q", "").strip()
        crop_id = self.request.GET.get("crop", "").strip()
        severity = self.request.GET.get("severity", "").strip()

        if q:
            qs = qs.filter(
                Q(name__icontains=q)
                | Q(symptoms__icontains=q)
                | Q(causes__icontains=q)
                | Q(scientific_name__icontains=q)
                | Q(crop__name__icontains=q)
            )
        if crop_id:
            qs = qs.filter(crop_id=crop_id)
        if severity:
            qs = qs.filter(severity=severity)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["filter_form"] = DiseaseLibraryFilterForm(self.request.GET)
        ctx["crops"] = Crop.objects.all().order_by("name")
        ctx["selected_crop"] = self.request.GET.get("crop", "")
        return ctx


class DiseaseDetailView(DetailView):
    """Full knowledge card for a single disease with treatment & prevention guidelines."""

    model = Disease
    template_name = "disease/disease_detail.html"
    context_object_name = "disease"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        # Fetch related diseases affecting the same crop
        ctx["related_diseases"] = (
            Disease.objects.filter(crop=self.object.crop)
            .exclude(pk=self.object.pk)
            .select_related("crop")[:4]
        )
        return ctx


class DiseaseScanCreateView(LoginRequiredMixin, CreateView):
    """
    Secure crop leaf image upload view.
    Validates file format, runs pluggable prediction service, and records scan history.
    Never hallucinates diagnoses if AI model is not configured.
    """

    model = DiseaseScan
    form_class = DiseaseScanForm
    template_name = "disease/scan_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        response = super().form_valid(form)

        # Run pluggable prediction service
        service = get_prediction_service()
        pred_result = service.predict(self.object.image.path)

        if pred_result.is_available:
            self.object.ai_available = True
            self.object.confidence_percent = pred_result.confidence
            self.object.raw_model_output = pred_result.to_dict()

            if pred_result.is_healthy:
                self.object.is_healthy = True
                self.object.status = "done"
                self.object.severity = "low"
                self.object.treatment_guidance = "No treatment necessary. Plant shows healthy foliage."
                self.object.preventive_measures = "Continue optimal irrigation and balanced plant nutrition."
            else:
                self.object.is_healthy = False
                self.object.status = "done"

                # Match against local Disease database
                matched_disease = None
                if pred_result.label:
                    matched_disease = Disease.objects.filter(
                        Q(name__iexact=pred_result.label) | Q(name__icontains=pred_result.label)
                    ).first()

                if matched_disease:
                    self.object.predicted_disease = matched_disease
                    self.object.severity = matched_disease.severity
                    self.object.treatment_guidance = matched_disease.treatment
                    self.object.preventive_measures = matched_disease.prevention
                else:
                    self.object.severity = pred_result.severity or "moderate"
                    self.object.treatment_guidance = (
                        f"Suspected '{pred_result.label}'. Isolate affected leaves and consult agricultural extension officer."
                    )

                # Send alert to farmer
                disease_name = matched_disease.name if matched_disease else (pred_result.label or "Crop Disease")
                notify(
                    self.request.user,
                    "disease",
                    f"Crop Disease Flagged: {disease_name}",
                    f"Leaf scan detected {disease_name} (Confidence: {pred_result.confidence}%). Review treatment guidance.",
                    severity="critical" if self.object.severity in ("high", "critical") else "warning",
                )
        else:
            # AI is unconfigured — Never invent or mock a diagnosis
            self.object.ai_available = False
            self.object.status = "unavailable"
            self.object.is_healthy = False
            self.object.predicted_disease = None
            self.object.confidence_percent = None
            self.object.severity = "unknown"
            self.object.raw_model_output = pred_result.to_dict()

            # Provide default advisory for manual review
            if self.object.crop_cycle and self.object.crop_cycle.crop:
                crop_name = self.object.crop_cycle.crop.name
                self.object.preventive_measures = (
                    f"Regularly scout {crop_name} fields for early leaf spots, avoid overhead irrigation, "
                    "and ensure adequate plant spacing for airflow."
                )
            else:
                self.object.preventive_measures = (
                    "Regularly scout field for early leaf discoloration, maintain hygiene, "
                    "and avoid handling wet plants."
                )

        self.object.save()
        return response

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        service = get_prediction_service()
        ctx["ai_available"] = service.is_ai_available()
        return ctx

    def get_success_url(self):
        return reverse_lazy("disease:scan_result", kwargs={"pk": self.object.pk})


class DiseaseScanResultView(LoginRequiredMixin, DetailView):
    """Detailed leaf scan assessment, symptoms analysis, and treatment guidance."""

    model = DiseaseScan
    template_name = "disease/scan_result.html"
    context_object_name = "scan"

    def get_queryset(self):
        user = self.request.user
        if getattr(user, "is_officer_user", False):
            return DiseaseScan.objects.all().select_related(
                "predicted_disease", "crop_cycle", "crop_cycle__crop", "crop_cycle__farm", "farmer"
            )
        return DiseaseScan.objects.filter(farmer=user).select_related(
            "predicted_disease", "crop_cycle", "crop_cycle__crop", "crop_cycle__farm"
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        scan = self.object
        service = get_prediction_service()
        ctx["ai_available"] = service.is_ai_available()

        # Related catalog diseases for comparison
        target_crop = None
        if scan.crop_cycle and scan.crop_cycle.crop:
            target_crop = scan.crop_cycle.crop
        elif scan.predicted_disease and scan.predicted_disease.crop:
            target_crop = scan.predicted_disease.crop

        if target_crop:
            ctx["crop_diseases"] = Disease.objects.filter(crop=target_crop).select_related("crop")
        else:
            ctx["crop_diseases"] = Disease.objects.select_related("crop")[:6]

        return ctx


class DiseaseScanHistoryView(LoginRequiredMixin, ListView):
    """Farmer's leaf scan history with filter by status, severity, and multi-tenant security."""

    model = DiseaseScan
    template_name = "disease/scan_history.html"
    context_object_name = "scans"
    paginate_by = 12

    def get_queryset(self):
        # Multi-tenant isolation: Only current farmer's records
        qs = DiseaseScan.objects.filter(farmer=self.request.user).select_related(
            "predicted_disease", "crop_cycle", "crop_cycle__crop"
        )

        status = self.request.GET.get("status", "").strip()
        severity = self.request.GET.get("severity", "").strip()
        crop_id = self.request.GET.get("crop", "").strip()

        if status:
            qs = qs.filter(status=status)
        if severity:
            qs = qs.filter(severity=severity)
        if crop_id:
            qs = qs.filter(crop_cycle__crop_id=crop_id)

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        farmer_scans = DiseaseScan.objects.filter(farmer=self.request.user)
        ctx["total_scans"] = farmer_scans.count()
        ctx["healthy_count"] = farmer_scans.filter(is_healthy=True).count()
        ctx["disease_flagged_count"] = farmer_scans.filter(
            is_healthy=False, predicted_disease__isnull=False
        ).count()
        ctx["unclassified_count"] = farmer_scans.filter(status="unavailable").count()
        ctx["filter_form"] = DiseaseScanFilterForm(self.request.GET)
        ctx["crops"] = Crop.objects.all().order_by("name")
        ctx["selected_status"] = self.request.GET.get("status", "")
        ctx["selected_severity"] = self.request.GET.get("severity", "")
        return ctx


class DiseaseScanDeleteView(LoginRequiredMixin, DeleteView):
    """Allows farmer to delete their own scan report and cleanup stored image."""

    model = DiseaseScan
    success_url = reverse_lazy("disease:scan_history")

    def get_queryset(self):
        user = self.request.user
        if getattr(user, "is_admin_user", False):
            return DiseaseScan.objects.all()
        return DiseaseScan.objects.filter(farmer=user)

    def delete(self, request, *args, **kwargs):
        obj = self.get_object()
        # Clean up file from disk
        if obj.image and os.path.isfile(obj.image.path):
            try:
                os.remove(obj.image.path)
            except OSError:
                pass
        messages.success(request, f"Scan #{obj.pk} was deleted successfully.")
        return super().delete(request, *args, **kwargs)
