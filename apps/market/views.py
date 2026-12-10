from datetime import date, timedelta
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, TemplateView, CreateView, DeleteView

from apps.crops.models import Crop
from .models import Market, MarketPrice, PriceAlert
from .forms import MarketPriceFilterForm, PriceAlertForm
from .services import calculate_price_trends, compare_markets_for_crop, evaluate_active_price_alerts_for_price


class MarketPriceListView(ListView):
    """Mandi price observation board with date, crop, market and location filtering."""

    model = MarketPrice
    template_name = "market/price_list.html"
    context_object_name = "prices"
    paginate_by = 25

    def get_queryset(self):
        qs = MarketPrice.objects.select_related("market", "crop").order_by("-date", "crop__name")
        crop_id = self.request.GET.get("crop")
        market_id = self.request.GET.get("market")
        state = self.request.GET.get("state")
        start_date = self.request.GET.get("start_date")
        end_date = self.request.GET.get("end_date")

        if crop_id:
            qs = qs.filter(crop_id=crop_id)
        if market_id:
            qs = qs.filter(market_id=market_id)
        if state:
            qs = qs.filter(market__state__icontains=state.strip())
        if start_date:
            qs = qs.filter(date__gte=start_date)
        if end_date:
            qs = qs.filter(date__lte=end_date)

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["crops"] = Crop.objects.all().order_by("name")
        ctx["markets"] = Market.objects.all().order_by("name")
        ctx["filter_form"] = MarketPriceFilterForm(self.request.GET)
        ctx["selected_crop"] = self.request.GET.get("crop", "")
        ctx["selected_market"] = self.request.GET.get("market", "")
        ctx["unit_display"] = self.request.GET.get("unit_display", "quintal")
        return ctx


class PriceComparisonView(TemplateView):
    """
    Crop-wise and location-wise price comparison across all mandis.
    Normalizes units to both ₹/Quintal and ₹/kg, highlighting top selling venues.
    """

    template_name = "market/comparison.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        crop_id = self.request.GET.get("crop")
        state = self.request.GET.get("state", "").strip()

        ctx["crops"] = Crop.objects.all().order_by("name")
        ctx["selected_crop"] = crop_id
        ctx["selected_state"] = state
        ctx["unit_display"] = self.request.GET.get("unit_display", "quintal")

        target_crop = None
        if crop_id:
            target_crop = Crop.objects.filter(pk=crop_id).first()
        elif ctx["crops"].exists():
            target_crop = ctx["crops"].first()
            ctx["selected_crop"] = str(target_crop.pk)

        if target_crop:
            ctx["target_crop"] = target_crop
            comparison = compare_markets_for_crop(crop=target_crop, state=state or None)
            ctx["comparison"] = comparison
            ctx["rows"] = comparison["rows"]
            ctx["best_mandi"] = comparison["best_mandi"]
            ctx["lowest_mandi"] = comparison["lowest_mandi"]
            ctx["price_spread"] = comparison["price_spread"]

        return ctx


class PriceTrendView(TemplateView):
    """
    Historical mandi price time series with Chart.js analytics and trend indicators.
    Strictly displays actual recorded data; estimates are clearly tagged.
    """

    template_name = "market/trend.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        crop_id = self.request.GET.get("crop")
        market_id = self.request.GET.get("market")
        days_str = self.request.GET.get("days", "30")

        try:
            days = int(days_str)
        except ValueError:
            days = 30

        ctx["crops"] = Crop.objects.all().order_by("name")
        ctx["markets"] = Market.objects.all().order_by("name")
        ctx["selected_crop"] = crop_id
        ctx["selected_market"] = market_id
        ctx["selected_days"] = str(days)

        target_crop = None
        if crop_id:
            target_crop = Crop.objects.filter(pk=crop_id).first()
        elif ctx["crops"].exists():
            target_crop = ctx["crops"].first()
            ctx["selected_crop"] = str(target_crop.pk)

        target_market = None
        if market_id:
            target_market = Market.objects.filter(pk=market_id).first()

        if target_crop:
            ctx["target_crop"] = target_crop
            ctx["target_market"] = target_market
            trends = calculate_price_trends(crop=target_crop, market=target_market, days=days)
            ctx["trends"] = trends
            ctx["history"] = trends["records"]

        return ctx


class PriceAlertListView(LoginRequiredMixin, ListView):
    """Dashboard for farmer's active and triggered mandi target-price alerts."""

    model = PriceAlert
    template_name = "market/alerts_list.html"
    context_object_name = "alerts"

    def get_queryset(self):
        # Multi-tenant isolation: Only the logged-in farmer's alerts
        return PriceAlert.objects.filter(farmer=self.request.user).select_related("crop", "market")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["form"] = PriceAlertForm()
        ctx["active_count"] = self.get_queryset().filter(is_active=True).count()
        ctx["triggered_count"] = self.get_queryset().filter(triggered=True).count()
        return ctx


class PriceAlertCreateView(LoginRequiredMixin, CreateView):
    """Creates a new target-price alert and immediately checks latest market data."""

    model = PriceAlert
    form_class = PriceAlertForm
    template_name = "market/alert_form.html"
    success_url = reverse_lazy("market:alert_list")

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        response = super().form_valid(form)

        # Check immediately against latest recorded price for this crop/market
        latest_price = (
            MarketPrice.objects.filter(crop=self.object.crop)
            .order_by("-date")
            .first()
        )
        if latest_price:
            self.object.evaluate_against_price(latest_price)

        messages.success(
            self.request,
            f"Price alert for {self.object.crop.name} ({self.object.get_condition_display()} ₹{self.object.target_price}/{self.object.unit}) created successfully.",
        )
        return response


class PriceAlertDeleteView(LoginRequiredMixin, DeleteView):
    """Deletes an alert record (multi-tenant protected)."""

    model = PriceAlert
    success_url = reverse_lazy("market:alert_list")

    def get_queryset(self):
        return PriceAlert.objects.filter(farmer=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Price alert removed.")
        return super().delete(request, *args, **kwargs)


class PriceAlertToggleView(LoginRequiredMixin, View):
    """Pauses or resumes an alert."""

    def post(self, request, pk):
        alert = get_object_or_404(PriceAlert, pk=pk, farmer=request.user)
        alert.is_active = not alert.is_active
        alert.save(update_fields=["is_active"])
        status_text = "resumed" if alert.is_active else "paused"
        messages.info(request, f"Alert for {alert.crop.name} has been {status_text}.")
        return redirect("market:alert_list")
