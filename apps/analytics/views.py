from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum, F
from django.views.generic import TemplateView, CreateView
from django.urls import reverse_lazy

from apps.crops.models import CropCycle
from apps.sales.models import Sale
from .models import Expense
from .forms import ExpenseForm
from .yield_prediction import predict_for_all_crops


class ExpenseCreateView(LoginRequiredMixin, CreateView):
    model = Expense
    form_class = ExpenseForm
    template_name = "analytics/expense_form.html"
    success_url = reverse_lazy("analytics:dashboard")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs


class AnalyticsDashboardView(LoginRequiredMixin, TemplateView):
    template_name = "analytics/dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        farmer = self.request.user

        cycles = CropCycle.objects.filter(farmer=farmer)
        sales = Sale.objects.filter(farmer=farmer)
        expenses = Expense.objects.filter(crop_cycle__farmer=farmer)

        total_revenue = sales.aggregate(total=Sum(F("quantity_kg") * F("price_per_kg")))["total"] or 0
        total_expenses = expenses.aggregate(total=Sum("amount"))["total"] or 0
        total_yield = cycles.aggregate(total=Sum("yield_quantity_kg"))["total"] or 0

        # Per-crop yield breakdown, for a bar chart
        yield_by_crop = (
            cycles.exclude(yield_quantity_kg__isnull=True)
            .values("crop__name")
            .annotate(total_yield=Sum("yield_quantity_kg"))
            .order_by("-total_yield")
        )

        # Per-crop revenue breakdown
        revenue_by_crop = (
            sales.values("crop__name")
            .annotate(total_revenue=Sum(F("quantity_kg") * F("price_per_kg")))
            .order_by("-total_revenue")
        )

        ctx.update({
            "total_revenue": total_revenue,
            "total_expenses": total_expenses,
            "total_profit": total_revenue - total_expenses,
            "total_yield": total_yield,
            "yield_by_crop": list(yield_by_crop),
            "revenue_by_crop": list(revenue_by_crop),
            "cycle_count": cycles.count(),
            "sale_count": sales.count(),
            "yield_predictions": predict_for_all_crops(farmer),
        })
        return ctx
