from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, ListView

from apps.alerts.models import notify
from apps.farmers.models import log_activity
from apps.farmers.permissions import OfficerRequiredMixin, get_client_ip
from .forms import GovernmentSchemeForm, SchemeApplicationForm
from .models import GovernmentScheme, SchemeApplication


class SchemeListView(LoginRequiredMixin, ListView):
    model = GovernmentScheme
    template_name = "schemes/scheme_list.html"
    context_object_name = "schemes"

    def get_queryset(self):
        qs = GovernmentScheme.objects.filter(is_active=True)
        q = self.request.GET.get("q", "").strip()
        cat = self.request.GET.get("category", "").strip()
        if q:
            qs = qs.filter(
                Q(title__icontains=q)
                | Q(code__icontains=q)
                | Q(provider__icontains=q)
                | Q(benefit_summary__icontains=q)
            )
        if cat:
            qs = qs.filter(category=cat)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        is_officer = getattr(user, "is_officer_user", False)
        if is_officer:
            apps_qs = SchemeApplication.objects.select_related("scheme", "farmer", "farm")
        else:
            apps_qs = SchemeApplication.objects.filter(farmer=user).select_related("scheme", "farm")

        approved_total = (
            apps_qs.filter(status__in=["approved", "disbursed"]).aggregate(
                total=Sum("requested_amount")
            )["total"]
            or 0
        )

        ctx.update({
            "applications": apps_qs[:25],
            "application_count": apps_qs.count(),
            "approved_total": approved_total,
            "categories": GovernmentScheme.CATEGORY_CHOICES,
            "status_choices": SchemeApplication.STATUS_CHOICES,
            "current_q": self.request.GET.get("q", ""),
            "current_category": self.request.GET.get("category", ""),
            "is_officer": is_officer,
        })
        return ctx


class SchemeCreateView(OfficerRequiredMixin, CreateView):
    model = GovernmentScheme
    form_class = GovernmentSchemeForm
    template_name = "schemes/scheme_form.html"
    success_url = reverse_lazy("schemes:list")

    def form_valid(self, form):
        resp = super().form_valid(form)
        log_activity(
            user=self.request.user,
            action="CREATE",
            model_name="GovernmentScheme",
            object_id=self.object.pk,
            object_repr=self.object.code,
            details=f"Added scheme '{self.object.title}'",
            ip_address=get_client_ip(self.request),
        )
        messages.success(self.request, f"Scheme '{self.object.title}' added successfully.")
        return resp


class SchemeApplyView(LoginRequiredMixin, CreateView):
    model = SchemeApplication
    form_class = SchemeApplicationForm
    template_name = "schemes/scheme_apply.html"
    success_url = reverse_lazy("schemes:list")

    def dispatch(self, request, *args, **kwargs):
        self.scheme = get_object_or_404(GovernmentScheme, pk=kwargs["pk"], is_active=True)
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def get_initial(self):
        initial = super().get_initial()
        if self.scheme.max_benefit_amount:
            initial["requested_amount"] = self.scheme.max_benefit_amount
        return initial

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["scheme"] = self.scheme
        return ctx

    def form_valid(self, form):
        form.instance.scheme = self.scheme
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(
            user=self.request.user,
            action="CREATE",
            model_name="SchemeApplication",
            object_id=self.object.pk,
            object_repr=f"{self.scheme.code} ({self.request.user.username})",
            details=f"Submitted subsidy application for {self.scheme.title}",
            ip_address=get_client_ip(self.request),
        )
        notify(
            farmer=self.request.user,
            notification_type="system",
            title=f"Scheme Application Submitted: {self.scheme.code}",
            message=f"Your application for {self.scheme.title} is now under review.",
            severity="info",
        )
        messages.success(self.request, f"Application submitted for {self.scheme.title}.")
        return resp


class SchemeApplicationReviewView(OfficerRequiredMixin, View):
    def post(self, request, pk):
        app_obj = get_object_or_404(SchemeApplication, pk=pk)
        new_status = request.POST.get("status", "").strip()
        remarks = request.POST.get("review_remarks", "").strip()
        valid_statuses = {choice[0] for choice in SchemeApplication.STATUS_CHOICES}

        if new_status not in valid_statuses:
            messages.error(request, "Invalid application status.")
            return redirect("schemes:list")

        app_obj.status = new_status
        app_obj.reviewer = request.user
        if remarks:
            app_obj.review_remarks = remarks
        app_obj.save(update_fields=["status", "reviewer", "review_remarks", "updated_at"])

        log_activity(
            user=request.user,
            action="REVIEW",
            model_name="SchemeApplication",
            object_id=app_obj.pk,
            object_repr=f"{app_obj.scheme.code} - {app_obj.farmer.username}",
            details=f"Status updated to {new_status}",
            ip_address=get_client_ip(request),
        )
        notify(
            farmer=app_obj.farmer,
            notification_type="system",
            title=f"Scheme Update: {app_obj.scheme.code}",
            message=f"Your application status is now '{app_obj.get_status_display()}'. {remarks}".strip(),
            severity="info" if new_status in ("approved", "disbursed") else "warning",
        )
        messages.success(request, f"Updated application #{app_obj.pk} to {app_obj.get_status_display()}.")
        return redirect("schemes:list")
