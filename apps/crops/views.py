from datetime import date, timedelta
from decimal import Decimal
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import (
    ListView, CreateView, UpdateView, DeleteView, DetailView, View, TemplateView
)

from apps.farmers.models import Farm
from .models import (
    Crop, CropCycle, CropGrowthStage, CultivationTask,
    CropInputApplication, create_default_growth_stages
)
from .forms import (
    CropCycleForm, CultivationTaskForm, CropInputApplicationForm, CropGrowthStageForm
)


class CropCatalogView(ListView):
    model = Crop
    template_name = "crops/catalog.html"
    context_object_name = "crops"
    paginate_by = 24

    def get_queryset(self):
        qs = Crop.objects.all()
        q = self.request.GET.get("q", "").strip()
        cat = self.request.GET.get("category", "").strip()
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(description__icontains=q))
        if cat:
            qs = qs.filter(category=cat)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = Crop.CATEGORY_CHOICES
        ctx["selected_cat"] = self.request.GET.get("category", "")
        ctx["q"] = self.request.GET.get("q", "")
        return ctx


class CropDetailView(DetailView):
    model = Crop
    template_name = "crops/crop_detail.html"
    context_object_name = "crop"


class CropCycleListView(LoginRequiredMixin, ListView):
    """List of all crop cycles for the logged-in farmer with filters, search, and KPIs."""

    model = CropCycle
    template_name = "crops/cycle_list.html"
    context_object_name = "cycles"
    paginate_by = 10

    def get_queryset(self):
        qs = CropCycle.objects.filter(farmer=self.request.user).select_related("crop", "farm")
        q = self.request.GET.get("q", "").strip()
        status = self.request.GET.get("status", "").strip()
        farm_id = self.request.GET.get("farm", "").strip()
        season = self.request.GET.get("season", "").strip()

        if q:
            qs = qs.filter(
                Q(crop__name__icontains=q) |
                Q(farm__name__icontains=q) |
                Q(notes__icontains=q)
            )
        if status:
            qs = qs.filter(status=status)
        if farm_id:
            qs = qs.filter(farm_id=farm_id)
        if season:
            qs = qs.filter(crop__season__icontains=season)

        return qs.distinct()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        farmer = self.request.user
        all_cycles = CropCycle.objects.filter(farmer=farmer)

        ctx["total_cycles"] = all_cycles.count()
        ctx["active_cycles_count"] = all_cycles.filter(status__in=["sown", "growing"]).count()
        ctx["planned_cycles_count"] = all_cycles.filter(status="planned").count()
        ctx["total_planted_acres"] = all_cycles.filter(status__in=["sown", "growing"]).aggregate(
            total=Sum("area_planted_acres")
        )["total"] or 0
        ctx["total_yield_kg"] = all_cycles.aggregate(total=Sum("yield_quantity_kg"))["total"] or 0

        ctx["farms"] = Farm.objects.filter(farmer=farmer)
        ctx["status_choices"] = CropCycle.STATUS_CHOICES
        ctx["q"] = self.request.GET.get("q", "")
        ctx["selected_status"] = self.request.GET.get("status", "")
        ctx["selected_farm"] = self.request.GET.get("farm", "")
        ctx["selected_season"] = self.request.GET.get("season", "")
        return ctx


class CropCycleDetailView(LoginRequiredMixin, DetailView):
    """Detailed command center for a single crop cycle: stages, tasks, inputs, rotation."""

    model = CropCycle
    template_name = "crops/cycle_detail.html"
    context_object_name = "cycle"

    def get_queryset(self):
        user = self.request.user
        if getattr(user, "is_officer_user", False):
            return CropCycle.objects.all().select_related("crop", "farm")
        return CropCycle.objects.filter(farmer=user).select_related("crop", "farm")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        cycle = self.object

        # 1. Growth stages
        stages = cycle.growth_stages.all()
        completed_stages = stages.filter(is_completed=True).count()
        total_stages = stages.count()
        stages_progress = int((completed_stages / total_stages) * 100) if total_stages else 0

        # 2. Cultivation tasks
        tasks = cycle.cultivation_tasks.all()
        pending_tasks = tasks.filter(is_completed=False)
        completed_tasks = tasks.filter(is_completed=True)

        # 3. Input applications (fertilizers & pesticides)
        inputs = cycle.input_applications.all()
        total_input_cost = inputs.aggregate(total=Sum("cost"))["total"] or 0

        # 4. Rotation history on this same farm
        farm_history = (
            CropCycle.objects.filter(farmer=self.request.user, farm=cycle.farm)
            .exclude(pk=cycle.pk)
            .select_related("crop")
            .order_by("-planned_sowing_date")[:5]
        )

        ctx.update({
            "stages": stages,
            "stages_progress": stages_progress,
            "pending_tasks": pending_tasks,
            "completed_tasks": completed_tasks,
            "inputs": inputs,
            "total_input_cost": total_input_cost,
            "farm_history": farm_history,
            "task_form": CultivationTaskForm(),
            "input_form": CropInputApplicationForm(),
        })
        return ctx


class CropCycleCreateView(LoginRequiredMixin, CreateView):
    model = CropCycle
    form_class = CropCycleForm
    template_name = "crops/cycle_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        response = super().form_valid(form)

        # Generate default growth stages if checked
        if form.cleaned_data.get("generate_default_stages", True):
            create_default_growth_stages(self.object)

        messages.success(self.request, f"Crop cycle for '{self.object.crop.name}' created successfully with growth stages!")
        return response

    def get_success_url(self):
        return reverse("crops:cycle_detail", kwargs={"pk": self.object.pk})


class CropCycleUpdateView(LoginRequiredMixin, UpdateView):
    model = CropCycle
    form_class = CropCycleForm
    template_name = "crops/cycle_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def get_queryset(self):
        user = self.request.user
        if getattr(user, "is_admin_user", False):
            return CropCycle.objects.all()
        return CropCycle.objects.filter(farmer=user)

    def form_valid(self, form):
        messages.success(self.request, "Crop cycle updated successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("crops:cycle_detail", kwargs={"pk": self.object.pk})


class CropCycleDeleteView(LoginRequiredMixin, DeleteView):
    model = CropCycle
    template_name = "crops/cycle_confirm_delete.html"
    success_url = reverse_lazy("crops:cycle_list")

    def get_queryset(self):
        user = self.request.user
        if getattr(user, "is_admin_user", False):
            return CropCycle.objects.all()
        return CropCycle.objects.filter(farmer=user)


# ==============================================================================
# CULTIVATION TASKS VIEWS
# ==============================================================================

class CultivationTaskCreateView(LoginRequiredMixin, CreateView):
    model = CultivationTask
    form_class = CultivationTaskForm

    def form_valid(self, form):
        cycle = get_object_or_404(CropCycle, pk=self.kwargs["cycle_id"], farmer=self.request.user)
        form.instance.crop_cycle = cycle
        form.save()
        messages.success(self.request, f"Task '{form.instance.title}' added.")
        return redirect("crops:cycle_detail", pk=cycle.pk)


class CultivationTaskToggleView(LoginRequiredMixin, View):
    """Toggle task completion status."""

    def post(self, request, pk):
        task = get_object_or_404(CultivationTask, pk=pk, crop_cycle__farmer=request.user)
        task.is_completed = not task.is_completed
        task.completed_date = date.today() if task.is_completed else None
        task.save()
        status_msg = "marked completed" if task.is_completed else "marked pending"
        messages.success(request, f"Task '{task.title}' {status_msg}.")
        return redirect("crops:cycle_detail", pk=task.crop_cycle.pk)


class CultivationTaskDeleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        task = get_object_or_404(CultivationTask, pk=pk, crop_cycle__farmer=request.user)
        cycle_pk = task.crop_cycle.pk
        task.delete()
        messages.success(request, "Task deleted.")
        return redirect("crops:cycle_detail", pk=cycle_pk)


class UpcomingTasksListView(LoginRequiredMixin, ListView):
    """Global task management feed across all of the farmer's crop cycles."""

    model = CultivationTask
    template_name = "crops/task_list.html"
    context_object_name = "tasks"
    paginate_by = 15

    def get_queryset(self):
        qs = (
            CultivationTask.objects.filter(crop_cycle__farmer=self.request.user)
            .select_related("crop_cycle__crop", "crop_cycle__farm")
        )
        status = self.request.GET.get("status", "pending")
        task_type = self.request.GET.get("type", "")
        priority = self.request.GET.get("priority", "")

        today = date.today()
        if status == "pending":
            qs = qs.filter(is_completed=False)
        elif status == "overdue":
            qs = qs.filter(is_completed=False, due_date__lt=today)
        elif status == "due_soon":
            qs = qs.filter(is_completed=False, due_date__gte=today, due_date__lte=today + timedelta(days=7))
        elif status == "completed":
            qs = qs.filter(is_completed=True)

        if task_type:
            qs = qs.filter(task_type=task_type)
        if priority:
            qs = qs.filter(priority=priority)

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        all_tasks = CultivationTask.objects.filter(crop_cycle__farmer=self.request.user)
        today = date.today()

        ctx["total_pending"] = all_tasks.filter(is_completed=False).count()
        ctx["total_overdue"] = all_tasks.filter(is_completed=False, due_date__lt=today).count()
        ctx["total_due_soon"] = all_tasks.filter(
            is_completed=False, due_date__gte=today, due_date__lte=today + timedelta(days=7)
        ).count()
        ctx["total_completed"] = all_tasks.filter(is_completed=True).count()

        ctx["selected_status"] = self.request.GET.get("status", "pending")
        ctx["selected_type"] = self.request.GET.get("type", "")
        ctx["selected_priority"] = self.request.GET.get("priority", "")
        ctx["task_types"] = CultivationTask.TASK_TYPE_CHOICES
        ctx["priorities"] = CultivationTask.PRIORITY_CHOICES
        return ctx


# ==============================================================================
# INPUT APPLICATIONS (FERTILIZER / PESTICIDE) VIEWS
# ==============================================================================

class CropInputApplicationCreateView(LoginRequiredMixin, CreateView):
    model = CropInputApplication
    form_class = CropInputApplicationForm

    def form_valid(self, form):
        cycle = get_object_or_404(CropCycle, pk=self.kwargs["cycle_id"], farmer=self.request.user)
        form.instance.crop_cycle = cycle
        form.save()
        messages.success(self.request, f"Logged {form.instance.get_application_type_display()}: {form.instance.product_name}.")
        return redirect("crops:cycle_detail", pk=cycle.pk)


class CropInputApplicationDeleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        item = get_object_or_404(CropInputApplication, pk=pk, crop_cycle__farmer=request.user)
        cycle_pk = item.crop_cycle.pk
        item.delete()
        messages.success(request, "Input record deleted.")
        return redirect("crops:cycle_detail", pk=cycle_pk)


# ==============================================================================
# GROWTH STAGE MANAGEMENT VIEWS
# ==============================================================================

class CropStageToggleView(LoginRequiredMixin, View):
    def post(self, request, pk):
        stage = get_object_or_404(CropGrowthStage, pk=pk, crop_cycle__farmer=request.user)
        stage.is_completed = not stage.is_completed
        stage.actual_end_date = date.today() if stage.is_completed else None
        stage.save()
        msg = "completed" if stage.is_completed else "reopened"
        messages.success(request, f"Stage '{stage.stage_name}' {msg}.")
        return redirect("crops:cycle_detail", pk=stage.crop_cycle.pk)


# ==============================================================================
# CROP ROTATION & FARM TIMELINE VIEW
# ==============================================================================

class FarmCropRotationView(LoginRequiredMixin, TemplateView):
    """Agronomic crop rotation history and soil diversity timeline for a specific farm."""

    template_name = "crops/rotation.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        farm = get_object_or_404(Farm, pk=kwargs["farm_id"], farmer=self.request.user)

        cycles = (
            CropCycle.objects.filter(farmer=self.request.user, farm=farm)
            .select_related("crop")
            .order_by("-planned_sowing_date")
        )

        # Analyze rotation sequence
        history = list(cycles)
        categories = [c.crop.category for c in history]
        has_legume = any(cat == "pulse" for cat in categories)
        unique_crops_count = len(set(c.crop.name for c in history))

        # Build rotation insights
        insights = []
        if has_legume:
            insights.append("✅ Legume/Pulse crop included in rotation (natural nitrogen fixation and soil replenishment).")
        else:
            insights.append("⚠️ Consider introducing a pulse crop (e.g. Groundnut, Gram) to boost soil nitrogen without chemical fertilizer.")

        if unique_crops_count >= 3:
            insights.append(f"✅ High crop diversity ({unique_crops_count} distinct varieties planted) lowers pest & pathogen cycles.")
        elif unique_crops_count > 1:
            insights.append("ℹ️ Moderate crop diversity. Rotating across distinct botanical families is recommended.")
        else:
            insights.append("⚠️ Monoculture risk detected. Avoid planting the same crop continuously in successive seasons.")

        ctx.update({
            "farm": farm,
            "cycles": history,
            "insights": insights,
            "unique_crops_count": unique_crops_count,
            "total_cycles_count": len(history),
            "other_farms": Farm.objects.filter(farmer=self.request.user).exclude(pk=farm.pk),
        })
        return ctx
