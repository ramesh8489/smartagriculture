from datetime import date, timedelta
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import Sum
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from apps.farmers.models import log_activity
from apps.farmers.permissions import FarmerOwnershipMixin, get_client_ip
from .forms import (
    LivestockGroupForm,
    AnimalRecordForm,
    DailyYieldLogForm,
    BreedingRecordForm,
    VaccinationScheduleForm,
    LivestockSaleForm,
    GrowOutBatchForm,
    BatchDailyLogForm,
    BatchCloseSaleForm,
)
from .models import (
    LivestockGroup,
    AnimalRecord,
    DailyYieldLog,
    BreedingRecord,
    VaccinationSchedule,
    LivestockSale,
    GrowOutBatch,
    BatchDailyLog,
    SPECIES_META,
)


def _species_redirect_url(species_slug):
    if species_slug in SPECIES_META:
        return reverse("livestock:species", kwargs={"species": species_slug})
    return reverse("livestock:hub")


class _SpeciesFormMixin:
    """Passes farmer and optional ?species=&sub_category=&breed= to forms and redirects back cleanly."""

    def get_species_slug(self):
        species = (self.request.GET.get("species") or self.request.POST.get("species") or "").strip()
        return species if species in SPECIES_META else ""

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        species = self.get_species_slug()
        if species:
            kwargs["species"] = species
        sub_cat = (self.request.GET.get("sub_category") or "").strip()
        breed = (self.request.GET.get("breed") or "").strip()
        if self.__class__.__name__ in ("LivestockGroupCreateView", "AnimalRecordCreateView", "AnimalRecordUpdateView"):
            if sub_cat:
                kwargs["sub_category"] = sub_cat
            if breed:
                kwargs["breed"] = breed
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        species = self.get_species_slug()
        ctx["species_slug"] = species
        ctx["species_meta"] = SPECIES_META.get(species)
        ctx["species_catalog"] = {
            k: {
                "categories": [[c[0], f"{c[0]} ({c[1]})"] for c in v.get("categories", [])],
                "breeds": v.get("breeds", []),
            }
            for k, v in SPECIES_META.items()
        }
        ctx["back_url"] = _species_redirect_url(species)
        return ctx

    def get_success_url(self):
        species = self.get_species_slug()
        if not species and hasattr(self, "object"):
            if hasattr(self.object, "animal_type"):
                species = self.object.animal_type
            elif hasattr(self.object, "group") and self.object.group:
                species = self.object.group.animal_type
        return _species_redirect_url(species)


class LivestockHubView(LoginRequiredMixin, FarmerOwnershipMixin, TemplateView):
    """Master livestock command center with separate species portals for Cow, Goat, Hen, Pig, Buffalo, Sheep, Duck."""

    template_name = "livestock/hub.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        groups = self.filter_by_owner(LivestockGroup.objects.select_related("farm"))
        animals = self.filter_by_owner(AnimalRecord.objects.select_related("group"))
        yield_logs = self.filter_by_owner(DailyYieldLog.objects.select_related("group", "animal"))
        breeding_logs = self.filter_by_owner(BreedingRecord.objects.select_related("group", "animal"))
        vaccinations = self.filter_by_owner(VaccinationSchedule.objects.select_related("group", "animal"))
        sales = self.filter_by_owner(LivestockSale.objects.select_related("group", "animal"))

        total_animals = groups.aggregate(total=Sum("count"))["total"] or 0
        milk_liters = (
            yield_logs.filter(yield_type="milk_liters").aggregate(total=Sum("quantity"))["total"]
            or Decimal("0")
        )
        eggs_count = (
            yield_logs.filter(yield_type="eggs_count").aggregate(total=Sum("quantity"))["total"]
            or Decimal("0")
        )
        yield_revenue = yield_logs.aggregate(total=Sum("revenue_amount"))["total"] or Decimal("0")
        sales_revenue = sales.aggregate(total=Sum("total_amount"))["total"] or Decimal("0")
        total_revenue = yield_revenue + sales_revenue

        feed_cost = yield_logs.aggregate(total=Sum("feed_cost"))["total"] or Decimal("0")
        vet_cost = vaccinations.aggregate(total=Sum("cost"))["total"] or Decimal("0")
        total_costs = feed_cost + vet_cost
        pending_vaccines = vaccinations.filter(is_completed=False)
        pending_deliveries = breeding_logs.filter(status__in=["pending", "confirmed"])

        # Per-species breakdown cards (Cow, Buffalo, Goat, Sheep, Hen, Pig, Duck)
        species_cards = []
        for slug, meta in SPECIES_META.items():
            sp_groups = groups.filter(animal_type=slug)
            sp_count = sp_groups.aggregate(total=Sum("count"))["total"] or 0
            sp_tagged = animals.filter(group__animal_type=slug).count()
            sp_yield_rev = yield_logs.filter(group__animal_type=slug).aggregate(total=Sum("revenue_amount"))["total"] or Decimal("0")
            sp_sales_rev = sales.filter(group__animal_type=slug).aggregate(total=Sum("total_amount"))["total"] or Decimal("0")
            sp_vaccines = pending_vaccines.filter(group__animal_type=slug).count()
            species_cards.append({
                "slug": slug,
                "meta": meta,
                "group_count": sp_groups.count(),
                "total_count": sp_count,
                "tagged_count": sp_tagged,
                "revenue": sp_yield_rev + sp_sales_rev,
                "pending_vaccines": sp_vaccines,
            })

        ctx.update({
            "species_cards": species_cards,
            "species_chart": {
                "labels": [c["meta"]["label"] for c in species_cards],
                "counts": [int(c["total_count"]) for c in species_cards],
                "revenues": [float(c["revenue"]) for c in species_cards],
                "has_data": any(c["total_count"] > 0 or c["revenue"] > 0 for c in species_cards),
            },
            "groups": groups,
            "yield_logs": yield_logs[:12],
            "vaccinations": vaccinations[:12],
            "breeding_logs": breeding_logs[:10],
            "sales": sales[:10],
            "total_animals": total_animals,
            "milk_liters": milk_liters,
            "eggs_count": eggs_count,
            "total_revenue": total_revenue,
            "total_costs": total_costs,
            "net_profit": total_revenue - total_costs,
            "pending_vaccines_count": pending_vaccines.count(),
            "pending_deliveries_count": pending_deliveries.count(),
            "active_batches_count": self.filter_by_owner(GrowOutBatch.objects.filter(status="active")).count(),
            "today": date.today(),
        })
        return ctx


class SpeciesWorkspaceView(LoginRequiredMixin, FarmerOwnershipMixin, TemplateView):
    """Dedicated management workspace for a single species (cow, goat, hen, pig, buffalo, sheep, duck)."""

    template_name = "livestock/species_workspace.html"

    def dispatch(self, request, *args, **kwargs):
        self.species = kwargs.get("species", "").strip().lower()
        if self.species not in SPECIES_META:
            raise Http404("Unknown livestock species.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        sp = self.species
        meta = SPECIES_META[sp]
        selected_category = self.request.GET.get("category", "").strip()

        all_groups = self.filter_by_owner(LivestockGroup.objects.filter(animal_type=sp).select_related("farm"))
        all_animals = self.filter_by_owner(AnimalRecord.objects.filter(group__animal_type=sp).select_related("group"))

        groups = all_groups.filter(sub_category=selected_category) if selected_category else all_groups
        animals = all_animals.filter(sub_category=selected_category) if selected_category else all_animals

        yield_logs = self.filter_by_owner(DailyYieldLog.objects.filter(group__animal_type=sp).select_related("group", "animal"))
        breeding_logs = self.filter_by_owner(BreedingRecord.objects.filter(group__animal_type=sp).select_related("group", "animal"))
        vaccinations = self.filter_by_owner(VaccinationSchedule.objects.filter(group__animal_type=sp).select_related("group", "animal"))
        sales = self.filter_by_owner(LivestockSale.objects.filter(group__animal_type=sp).select_related("group", "animal"))

        total_count = groups.aggregate(total=Sum("count"))["total"] or 0
        total_yield_qty = yield_logs.aggregate(total=Sum("quantity"))["total"] or Decimal("0")
        yield_rev = yield_logs.aggregate(total=Sum("revenue_amount"))["total"] or Decimal("0")
        sales_rev = sales.aggregate(total=Sum("total_amount"))["total"] or Decimal("0")
        feed_cost = yield_logs.aggregate(total=Sum("feed_cost"))["total"] or Decimal("0")
        vet_cost = vaccinations.aggregate(total=Sum("cost"))["total"] or Decimal("0")

        # Sub-category cards (e.g. Country Chicken, Layer, Broiler, Chicks inside Hen; Milking, Dry, Calf inside Cow)
        category_cards = []
        for c_en, c_ta, c_desc in meta.get("categories", []):
            cat_groups = all_groups.filter(sub_category=c_en)
            cat_headcount = cat_groups.aggregate(total=Sum("count"))["total"] or 0
            cat_tags = all_animals.filter(sub_category=c_en).count()
            category_cards.append({
                "name": c_en,
                "tamil": c_ta,
                "desc": c_desc,
                "shed_count": cat_groups.count(),
                "headcount": cat_headcount,
                "tagged_count": cat_tags,
            })

        # 7-day trend chart data
        today = date.today()
        trend_labels, trend_yields, trend_costs, trend_revs = [], [], [], []
        for offset in range(6, -1, -1):
            d = today - timedelta(days=offset)
            day_qs = yield_logs.filter(log_date=d)
            trend_labels.append(d.strftime("%b %d"))
            trend_yields.append(float(day_qs.aggregate(total=Sum("quantity"))["total"] or 0))
            trend_costs.append(float(day_qs.aggregate(total=Sum("feed_cost"))["total"] or 0))
            trend_revs.append(float(day_qs.aggregate(total=Sum("revenue_amount"))["total"] or 0))

        ctx.update({
            "species_slug": sp,
            "meta": meta,
            "all_species": SPECIES_META,
            "species_batches": [
                {"batch": b, "pnl": b.get_pnl_summary()}
                for b in self.filter_by_owner(GrowOutBatch.objects.filter(species=sp))[:6]
            ],
            "selected_category": selected_category,
            "category_cards": category_cards,
            "breed_list": meta.get("breeds", []),
            "trend_chart": {
                "labels": trend_labels,
                "yields": trend_yields,
                "costs": trend_costs,
                "revenues": trend_revs,
                "has_data": any(v > 0 for v in trend_yields + trend_costs + trend_revs),
            },
            "groups": groups,
            "animals": animals,
            "yield_logs": yield_logs[:25],
            "breeding_logs": breeding_logs[:20],
            "vaccinations": vaccinations[:20],
            "sales": sales[:20],
            "total_count": total_count,
            "tagged_count": animals.count(),
            "pregnant_count": animals.filter(status="pregnant").count(),
            "total_yield_qty": total_yield_qty,
            "total_revenue": yield_rev + sales_rev,
            "total_costs": feed_cost + vet_cost,
            "net_profit": (yield_rev + sales_rev) - (feed_cost + vet_cost),
            "pending_vaccines": vaccinations.filter(is_completed=False).count(),
            "today": today,
        })
        return ctx


class LivestockGroupCreateView(_SpeciesFormMixin, LoginRequiredMixin, CreateView):
    model = LivestockGroup
    form_class = LivestockGroupForm
    template_name = "livestock/form.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        label = ctx["species_meta"]["label"] if ctx["species_meta"] else "Livestock / Poultry"
        ctx["page_title"] = f"Add {label} Shed / Batch"
        return ctx

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "LivestockGroup", self.object.pk, self.object.name, ip_address=get_client_ip(self.request))
        messages.success(self.request, f"Group '{self.object.name}' added.")
        return resp


class LivestockGroupDeleteView(LoginRequiredMixin, FarmerOwnershipMixin, DeleteView):
    model = LivestockGroup
    template_name = "livestock/confirm_delete.html"

    def get_queryset(self):
        return self.filter_by_owner(LivestockGroup.objects.all())

    def get_success_url(self):
        return _species_redirect_url(self.object.animal_type)


class AnimalRecordCreateView(_SpeciesFormMixin, LoginRequiredMixin, CreateView):
    model = AnimalRecord
    form_class = AnimalRecordForm
    template_name = "livestock/form.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        label = ctx["species_meta"]["label"] if ctx["species_meta"] else "Animal"
        ctx["page_title"] = f"Register {label} Tag / Profile"
        return ctx

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "AnimalRecord", self.object.pk, self.object.tag_id, ip_address=get_client_ip(self.request))
        messages.success(self.request, f"Animal tag '{self.object.tag_id}' registered.")
        return resp


class AnimalRecordUpdateView(_SpeciesFormMixin, LoginRequiredMixin, FarmerOwnershipMixin, UpdateView):
    model = AnimalRecord
    form_class = AnimalRecordForm
    template_name = "livestock/form.html"

    def get_queryset(self):
        return self.filter_by_owner(AnimalRecord.objects.select_related("group"))

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = f"Edit Animal {self.object.tag_id}"
        return ctx

    def form_valid(self, form):
        resp = super().form_valid(form)
        log_activity(self.request.user, "UPDATE", "AnimalRecord", self.object.pk, self.object.tag_id, ip_address=get_client_ip(self.request))
        messages.success(self.request, f"Updated '{self.object.tag_id}'.")
        return resp


class DailyYieldLogCreateView(_SpeciesFormMixin, LoginRequiredMixin, CreateView):
    model = DailyYieldLog
    form_class = DailyYieldLogForm
    template_name = "livestock/form.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        label = ctx["species_meta"]["label"] if ctx["species_meta"] else "Livestock"
        ctx["page_title"] = f"Log {label} Yield & Feed"
        return ctx

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "DailyYieldLog", self.object.pk, self.object.group.name, ip_address=get_client_ip(self.request))
        messages.success(self.request, "Daily yield & feed log recorded.")
        return resp


class BreedingRecordCreateView(_SpeciesFormMixin, LoginRequiredMixin, CreateView):
    model = BreedingRecord
    form_class = BreedingRecordForm
    template_name = "livestock/form.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        meta = ctx["species_meta"]
        ctx["page_title"] = f"Log {meta['label']} {meta['birth_label']} / Breeding" if meta else "Log Breeding / Birth Event"
        return ctx

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "BreedingRecord", self.object.pk, self.object.group.name, ip_address=get_client_ip(self.request))
        messages.success(self.request, "Breeding / birth record saved.")
        return resp


class BreedingRecordCompleteView(LoginRequiredMixin, FarmerOwnershipMixin, View):
    def post(self, request, pk):
        rec = get_object_or_404(self.filter_by_owner(BreedingRecord.objects.select_related("group")), pk=pk)
        rec.status = "delivered"
        if not rec.actual_delivery_date:
            rec.actual_delivery_date = date.today()
        rec.save(update_fields=["status", "actual_delivery_date"])
        log_activity(request.user, "UPDATE", "BreedingRecord", rec.pk, rec.group.name, details="Marked delivered/hatched", ip_address=get_client_ip(request))
        messages.success(request, "Breeding event marked delivered / hatched.")
        return redirect(_species_redirect_url(rec.group.animal_type))


class VaccinationCreateView(_SpeciesFormMixin, LoginRequiredMixin, CreateView):
    model = VaccinationSchedule
    form_class = VaccinationScheduleForm
    template_name = "livestock/form.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        label = ctx["species_meta"]["label"] if ctx["species_meta"] else "Livestock"
        ctx["page_title"] = f"Schedule {label} Vaccine / Treatment"
        return ctx

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "VaccinationSchedule", self.object.pk, self.object.vaccine_name, ip_address=get_client_ip(self.request))
        messages.success(self.request, f"Health record '{self.object.vaccine_name}' saved.")
        return resp


class VaccinationCompleteView(LoginRequiredMixin, FarmerOwnershipMixin, View):
    def post(self, request, pk):
        sched = get_object_or_404(self.filter_by_owner(VaccinationSchedule.objects.select_related("group")), pk=pk)
        sched.is_completed = True
        if not sched.administered_date:
            sched.administered_date = date.today()
        sched.save(update_fields=["is_completed", "administered_date"])
        log_activity(request.user, "UPDATE", "VaccinationSchedule", sched.pk, sched.vaccine_name, details="Marked completed", ip_address=get_client_ip(request))
        messages.success(request, f"Marked '{sched.vaccine_name}' as completed.")
        next_url = request.POST.get("next") or _species_redirect_url(sched.group.animal_type)
        return redirect(next_url)


class LivestockSaleCreateView(_SpeciesFormMixin, LoginRequiredMixin, CreateView):
    model = LivestockSale
    form_class = LivestockSaleForm
    template_name = "livestock/form.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        label = ctx["species_meta"]["label"] if ctx["species_meta"] else "Livestock"
        ctx["page_title"] = f"Record {label} Sale"
        return ctx

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "LivestockSale", self.object.pk, self.object.buyer_name, ip_address=get_client_ip(self.request))
        messages.success(self.request, f"Livestock sale (₹{self.object.total_amount}) recorded.")
        return resp


class BatchListView(LoginRequiredMixin, FarmerOwnershipMixin, ListView):
    """Lists all bulk stall-fed / grow-out batches with live Profit & Loss summaries."""

    model = GrowOutBatch
    template_name = "livestock/batch_list.html"
    context_object_name = "batches"

    def get_queryset(self):
        qs = self.filter_by_owner(GrowOutBatch.objects.all())
        sp = self.request.GET.get("species", "").strip()
        st = self.request.GET.get("status", "").strip()
        if sp in SPECIES_META:
            qs = qs.filter(species=sp)
        if st in {"active", "ready_for_sale", "sold_closed"}:
            qs = qs.filter(status=st)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        rows = []
        total_invested = Decimal("0.00")
        total_rev = Decimal("0.00")
        for b in ctx["batches"]:
            pnl = b.get_pnl_summary()
            rows.append({"batch": b, "pnl": pnl})
            total_invested += pnl["total_investment"]
            total_rev += pnl["total_revenue"]
        ctx.update({
            "batch_rows": rows,
            "total_invested": total_invested,
            "total_revenue": total_rev,
            "net_profit": total_rev - total_invested,
            "species_choices": LivestockGroup.ANIMAL_TYPE_CHOICES,
            "status_choices": GrowOutBatch.STATUS_CHOICES,
            "current_species": self.request.GET.get("species", ""),
            "current_status": self.request.GET.get("status", ""),
        })
        return ctx


class BatchCreateView(_SpeciesFormMixin, LoginRequiredMixin, CreateView):
    model = GrowOutBatch
    form_class = GrowOutBatchForm
    template_name = "livestock/form.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        label = ctx["species_meta"]["label"] if ctx["species_meta"] else "Livestock"
        ctx["page_title"] = f"Start New {label} Bulk Batch (P&L Tracker)"
        ctx["back_url"] = reverse("livestock:batch_list")
        return ctx

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        form.instance.current_count = form.cleaned_data["initial_count"]
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "GrowOutBatch", self.object.pk, self.object.batch_name, ip_address=get_client_ip(self.request))
        messages.success(self.request, f"Bulk batch '{self.object.batch_name}' started! Log daily feed, labor, and weights below.")
        return resp

    def get_success_url(self):
        return reverse("livestock:batch_detail", kwargs={"pk": self.object.pk})


class BatchDetailView(LoginRequiredMixin, FarmerOwnershipMixin, DetailView):
    """Single-screen Bulk Batch Daily Expense/Weight Tracker + Final Profit & Loss Statement."""

    model = GrowOutBatch
    template_name = "livestock/batch_detail.html"
    context_object_name = "batch"

    def get_queryset(self):
        return self.filter_by_owner(GrowOutBatch.objects.all())

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        batch = self.object
        pnl = batch.get_pnl_summary()
        logs_asc = list(batch.daily_logs.order_by("log_date", "created_at"))
        logs_desc = list(reversed(logs_asc))

        ctx.update({
            "pnl": pnl,
            "daily_logs": logs_desc,
            "daily_form": kwargs.get("daily_form") or BatchDailyLogForm(initial={"log_date": date.today()}),
            "close_form": kwargs.get("close_form") or BatchCloseSaleForm(
                initial={
                    "final_sale_date": date.today(),
                    "final_sold_count": batch.current_count,
                    "final_total_weight_kg": pnl["latest_total_wt"],
                }
            ),
            "species_meta": SPECIES_META.get(batch.species),
            "chart_data": {
                "labels": [l.log_date.strftime("%b %d") for l in logs_asc],
                "feed": [float(l.feed_cost) for l in logs_asc],
                "labor": [float(l.labor_cost) for l in logs_asc],
                "med": [float(l.medicine_other_cost) for l in logs_asc],
                "weights": [float(l.total_weight_kg or 0) for l in logs_asc],
                "has_data": len(logs_asc) > 0,
            },
        })
        return ctx

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = BatchDailyLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.farmer = request.user
            log.batch = self.object

            if log.mortality_count > 0:
                self.object.current_count = max(0, self.object.current_count - log.mortality_count)
                self.object.save(update_fields=["current_count"])

            if log.avg_weight_kg and not log.total_weight_kg:
                log.total_weight_kg = round(log.avg_weight_kg * Decimal(self.object.current_count), 2)
            elif log.total_weight_kg and not log.avg_weight_kg and self.object.current_count > 0:
                log.avg_weight_kg = round(log.total_weight_kg / Decimal(self.object.current_count), 2)

            log.save()
            log_activity(
                request.user, "CREATE", "BatchDailyLog", log.pk, self.object.batch_name,
                details=f"Feed ₹{log.feed_cost}, Labor ₹{log.labor_cost}, Med ₹{log.medicine_other_cost}",
                ip_address=get_client_ip(request),
            )
            messages.success(request, f"Logged {log.log_date} expenses (₹{log.daily_expense}) & weight.")
            return redirect("livestock:batch_detail", pk=self.object.pk)

        return self.render_to_response(self.get_context_data(daily_form=form))


class BatchCloseSaleView(LoginRequiredMixin, FarmerOwnershipMixin, View):
    """Finalizes bulk batch sale and displays exact Final Profit or Loss."""

    def post(self, request, pk):
        batch = get_object_or_404(self.filter_by_owner(GrowOutBatch.objects.all()), pk=pk)
        form = BatchCloseSaleForm(request.POST, instance=batch)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.status = "sold_closed"
            obj.save()
            pnl = obj.get_pnl_summary()
            verdict = f"Net Profit +₹{pnl['net_profit']:,.0f}" if pnl["is_profitable"] else f"Net Loss -₹{abs(pnl['net_profit']):,.0f}"
            log_activity(
                request.user, "UPDATE", "GrowOutBatch", obj.pk, obj.batch_name,
                details=f"Batch sold to {obj.buyer_name} for ₹{obj.final_sale_revenue} ({verdict})",
                ip_address=get_client_ip(request),
            )
            messages.success(request, f"Batch sold & closed! {verdict} (ROI: {pnl['roi_pct']}%).")
        else:
            messages.error(request, "Please fill all required final sale details.")
        return redirect("livestock:batch_detail", pk=batch.pk)
