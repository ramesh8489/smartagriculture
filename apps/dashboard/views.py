import calendar
from datetime import date, timedelta
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Sum, F, Count
from django.views.generic import TemplateView

from apps.farmers.models import Farmer, Farm
from apps.crops.models import CropCycle
from apps.sales.models import Sale
from apps.analytics.models import Expense
from apps.weather.models import WeatherAlert, WeatherRecord
from apps.disease.models import DiseaseScan
from apps.alerts.models import Notification
from apps.irrigation.models import IrrigationSchedule, IrrigationLog


def _get_last_n_months(n=6):
    """Return a list of (year, month, label) for the last n calendar months up to today."""
    today = date.today()
    months = []
    curr_year = today.year
    curr_month = today.month
    for _ in range(n):
        label = f"{calendar.month_abbr[curr_month]} {curr_year}"
        months.append((curr_year, curr_month, label))
        curr_month -= 1
        if curr_month == 0:
            curr_month = 12
            curr_year -= 1
    months.reverse()
    return months


def get_monthly_finance_series(farmer=None, num_months=6):
    """
    Computes monthly sales and expenses for either a specific farmer or platform-wide (farmer=None).
    Returns database-agnostic series: labels, sales, expenses, net, and has_data flag.
    """
    months = _get_last_n_months(num_months)
    labels = [m[2] for m in months]
    sales_data = []
    expense_data = []
    net_data = []

    for year, month, _ in months:
        days_in_month = calendar.monthrange(year, month)[1]
        start_date = date(year, month, 1)
        end_date = date(year, month, days_in_month)

        # Sales aggregation
        sale_qs = Sale.objects.filter(sale_date__gte=start_date, sale_date__lte=end_date)
        if farmer is not None:
            sale_qs = sale_qs.filter(farmer=farmer)
        m_sales = sale_qs.aggregate(total=Sum(F("quantity_kg") * F("price_per_kg")))["total"] or 0

        # Expense aggregation
        exp_qs = Expense.objects.filter(date__gte=start_date, date__lte=end_date)
        if farmer is not None:
            exp_qs = exp_qs.filter(crop_cycle__farmer=farmer)
        m_exp = exp_qs.aggregate(total=Sum("amount"))["total"] or 0

        m_sales_float = float(m_sales)
        m_exp_float = float(m_exp)
        sales_data.append(round(m_sales_float, 2))
        expense_data.append(round(m_exp_float, 2))
        net_data.append(round(m_sales_float - m_exp_float, 2))

    has_data = any(s > 0 for s in sales_data) or any(e > 0 for e in expense_data)
    return {
        "labels": labels,
        "sales": sales_data,
        "expenses": expense_data,
        "net": net_data,
        "has_data": has_data,
    }


def get_crop_distribution_data(farmer=None):
    """
    Computes acreage distribution by crop for either a specific farmer or platform-wide.
    Returns: labels, acres, counts, has_data.
    """
    qs = CropCycle.objects.all()
    if farmer is not None:
        qs = qs.filter(farmer=farmer)

    breakdown = (
        qs.values("crop__name")
        .annotate(total_acres=Sum("area_planted_acres"), count=Count("id"))
        .order_by("-total_acres")
    )

    labels = [b["crop__name"] for b in breakdown]
    acres = [float(b["total_acres"] or 0) for b in breakdown]
    counts = [b["count"] for b in breakdown]
    has_data = len(labels) > 0 and any(a > 0 for a in acres)

    return {
        "labels": labels,
        "acres": acres,
        "counts": counts,
        "has_data": has_data,
    }


def get_pending_tasks(farmer):
    """Collects actionable pending tasks for the farmer with urgency badges and links."""
    today = date.today()
    tasks = []

    # 1. Upcoming or overdue irrigation schedules
    irr_schedules = (
        IrrigationSchedule.objects.filter(crop_cycle__farmer=farmer, is_active=True)
        .select_related("crop_cycle__crop", "crop_cycle__farm")
        .order_by("next_scheduled_date")[:6]
    )
    for s in irr_schedules:
        is_overdue = s.next_scheduled_date < today
        days_diff = (s.next_scheduled_date - today).days
        if is_overdue:
            urgency = "danger"
            badge = f"Overdue by {abs(days_diff)}d"
        elif days_diff == 0:
            urgency = "warning"
            badge = "Due Today"
        elif days_diff <= 3:
            urgency = "info"
            badge = f"Due in {days_diff}d"
        else:
            urgency = "secondary"
            badge = f"{s.next_scheduled_date.strftime('%b %d')}"

        tasks.append({
            "category": "Irrigation",
            "icon": "bi-droplet-half",
            "title": f"Irrigate {s.crop_cycle.crop.name}",
            "subtitle": f"{s.crop_cycle.farm.name} • {s.get_method_display()} ({s.water_required_liters_per_acre} L/acre)",
            "badge": badge,
            "badge_class": urgency,
            "url": "/irrigation/",
            "sort_key": s.next_scheduled_date,
        })

    # 2. Harvest countdown or overdue harvests
    harvest_cycles = (
        CropCycle.objects.filter(
            farmer=farmer,
            status__in=["sown", "growing"],
            expected_harvest_date__isnull=False,
        )
        .select_related("crop", "farm")
        .order_by("expected_harvest_date")[:4]
    )
    for c in harvest_cycles:
        days_to_harvest = (c.expected_harvest_date - today).days
        if days_to_harvest < 0:
            urgency = "danger"
            badge = f"Past Due ({abs(days_to_harvest)}d)"
        elif days_to_harvest <= 7:
            urgency = "warning"
            badge = f"Harvest in {days_to_harvest}d"
        else:
            urgency = "info"
            badge = f"Est. {c.expected_harvest_date.strftime('%b %d')}"

        tasks.append({
            "category": "Harvest",
            "icon": "bi-flower1",
            "title": f"Harvest {c.crop.name}",
            "subtitle": f"{c.farm.name} ({c.area_planted_acres} acres) • Status: {c.get_status_display()}",
            "badge": badge,
            "badge_class": urgency,
            "url": "/crops/",
            "sort_key": c.expected_harvest_date,
        })

    # 3. Pending/partial buyer sales payments
    unpaid_sales = (
        Sale.objects.filter(farmer=farmer, payment_status__in=["pending", "partial"])
        .select_related("buyer", "crop")
        .order_by("-sale_date")[:4]
    )
    for s in unpaid_sales:
        tasks.append({
            "category": "Payment",
            "icon": "bi-currency-rupee",
            "title": f"Collect Payment from {s.buyer.name}",
            "subtitle": f"{s.crop.name} • Balance: ₹{s.balance_due:,.2f} of ₹{s.total_amount:,.2f}",
            "badge": s.get_payment_status_display(),
            "badge_class": "warning" if s.payment_status == "partial" else "danger",
            "url": f"/sales/{s.pk}/",
            "sort_key": s.sale_date,
        })

    # 4. Pending disease scans
    pending_scans = (
        DiseaseScan.objects.filter(farmer=farmer, status="pending")
        .order_by("-scanned_at")[:3]
    )
    for sc in pending_scans:
        tasks.append({
            "category": "Scan",
            "icon": "bi-bug",
            "title": f"Diagnostic Scan #{sc.pk}",
            "subtitle": "Processing disease diagnosis",
            "badge": "Pending Review",
            "badge_class": "secondary",
            "url": f"/disease/scans/{sc.pk}/",
            "sort_key": sc.scanned_at.date(),
        })

    # 5. Low-stock inventory alert tasks
    try:
        from apps.inventory.models import InventoryItem
        for item in InventoryItem.objects.filter(farmer=farmer):
            if item.is_low_stock or item.is_out_of_stock:
                tasks.append({
                    "category": "Inventory",
                    "icon": "bi-boxes",
                    "title": f"Restock {item.name}",
                    "subtitle": f"Available: {item.current_stock} {item.unit} (Min: {item.minimum_threshold} {item.unit})",
                    "badge": "Depleted" if item.is_out_of_stock else "Low Stock",
                    "badge_class": "danger" if item.is_out_of_stock else "warning",
                    "url": f"/inventory/purchases/create/?item={item.pk}",
                    "sort_key": today,
                })
    except Exception:
        pass

    tasks.sort(key=lambda t: t["sort_key"])
    return tasks[:8]


def get_recent_activities(farmer):
    """Collects recent actions across sales, scans, irrigations, and expenses into a unified feed."""
    activities = []

    # Recent sales
    for s in Sale.objects.filter(farmer=farmer).select_related("crop", "buyer").order_by("-sale_date")[:5]:
        activities.append({
            "icon": "bi-cash-coin",
            "color": "text-success",
            "badge_bg": "bg-success-subtle text-success",
            "title": f"Sold {s.quantity_kg}kg {s.crop.name} to {s.buyer.name}",
            "subtitle": f"Revenue: ₹{s.total_amount:,.2f} • Payment: {s.get_payment_status_display()}",
            "date": s.sale_date,
            "url": f"/sales/{s.pk}/",
        })

    # Recent disease scans
    for sc in DiseaseScan.objects.filter(farmer=farmer).order_by("-scanned_at")[:5]:
        result_text = "Healthy Leaf" if sc.is_healthy else (sc.predicted_disease.name if sc.predicted_disease else "Scan Pending")
        activities.append({
            "icon": "bi-shield-check" if sc.is_healthy else "bi-exclamation-triangle",
            "color": "text-success" if sc.is_healthy else "text-danger",
            "badge_bg": "bg-success-subtle text-success" if sc.is_healthy else "bg-danger-subtle text-danger",
            "title": f"Leaf Scan: {result_text}",
            "subtitle": f"Confidence: {sc.confidence_percent}%" if sc.confidence_percent else "Processing",
            "date": sc.scanned_at.date(),
            "url": f"/disease/scans/{sc.pk}/",
        })

    # Recent irrigation logs
    for log in (
        IrrigationLog.objects.filter(schedule__crop_cycle__farmer=farmer)
        .select_related("schedule__crop_cycle__crop")
        .order_by("-irrigated_on")[:5]
    ):
        activities.append({
            "icon": "bi-droplet",
            "color": "text-primary",
            "badge_bg": "bg-primary-subtle text-primary",
            "title": f"Irrigated {log.schedule.crop_cycle.crop.name}",
            "subtitle": f"Used {log.water_used_liters} L • Method: {log.schedule.get_method_display()}",
            "date": log.irrigated_on,
            "url": "/irrigation/history/",
        })

    # Recent expenses
    for exp in (
        Expense.objects.filter(crop_cycle__farmer=farmer)
        .select_related("crop_cycle__crop")
        .order_by("-date")[:5]
    ):
        activities.append({
            "icon": "bi-receipt",
            "color": "text-warning",
            "badge_bg": "bg-warning-subtle text-warning-emphasis",
            "title": f"Expense: {exp.get_category_display()} (₹{exp.amount:,.2f})",
            "subtitle": f"Crop: {exp.crop_cycle.crop.name}",
            "date": exp.date,
            "url": "/analytics/",
        })

    activities.sort(key=lambda a: a["date"], reverse=True)
    return activities[:6]


class FarmerDashboardView(LoginRequiredMixin, TemplateView):
    """Personalized statistics, Chart.js metrics, and actionable tasks for the logged-in farmer."""

    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        farmer = self.request.user

        farms = Farm.objects.filter(farmer=farmer)
        cycles = CropCycle.objects.filter(farmer=farmer)
        active_cycles = cycles.exclude(status__in=["harvested", "failed"]).select_related("crop", "farm")
        sales = Sale.objects.filter(farmer=farmer)
        expenses = Expense.objects.filter(crop_cycle__farmer=farmer)

        total_revenue = sales.aggregate(total=Sum(F("quantity_kg") * F("price_per_kg")))["total"] or 0
        total_expenses = expenses.aggregate(total=Sum("amount"))["total"] or 0
        net_profit = total_revenue - total_expenses

        total_land_acres = farms.aggregate(total=Sum("area_in_acres"))["total"] or 0
        planted_acres = active_cycles.aggregate(total=Sum("area_planted_acres"))["total"] or 0
        harvested_yield = cycles.filter(status="harvested").aggregate(total=Sum("yield_quantity_kg"))["total"] or 0

        weather_alerts = (
            WeatherAlert.objects.filter(farm__farmer=farmer, is_read=False)
            .select_related("farm")
            .order_by("-issued_at")[:5]
        )
        recent_weather = (
            WeatherRecord.objects.filter(farm__farmer=farmer)
            .select_related("farm")
            .order_by("-recorded_at")[:3]
        )
        unread_notifications = Notification.objects.filter(farmer=farmer, is_read=False).order_by("-created_at")[:5]

        finance_chart = get_monthly_finance_series(farmer=farmer, num_months=6)
        crop_chart = get_crop_distribution_data(farmer=farmer)
        pending_tasks = get_pending_tasks(farmer)
        recent_activities = get_recent_activities(farmer)

        ctx.update({
            "farmer": farmer,
            "farm_count": farms.count(),
            "total_land_acres": total_land_acres,
            "planted_acres": planted_acres,
            "active_cycles": active_cycles,
            "active_cycle_count": active_cycles.count(),
            "harvested_yield": harvested_yield,
            "total_revenue": total_revenue,
            "total_expenses": total_expenses,
            "net_profit": net_profit,
            "finance_chart": finance_chart,
            "crop_chart": crop_chart,
            "weather_alerts": weather_alerts,
            "recent_weather": recent_weather,
            "unread_notifications": unread_notifications,
            "pending_tasks": pending_tasks,
            "recent_activities": recent_activities,
        })
        return ctx


class AdminDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    """Platform-wide operational overview for staff/admin with real-time aggregates and Chart.js."""

    template_name = "dashboard/admin_home.html"

    def test_func(self):
        return self.request.user.is_staff

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        total_farmers = Farmer.objects.filter(is_farmer=True).count()
        total_farms = Farm.objects.count()
        total_land_acres = Farm.objects.aggregate(total=Sum("area_in_acres"))["total"] or 0

        all_cycles = CropCycle.objects.all()
        active_cycles = all_cycles.exclude(status__in=["harvested", "failed"])
        planted_acres = active_cycles.aggregate(total=Sum("area_planted_acres"))["total"] or 0

        total_sales = Sale.objects.count()
        total_revenue = Sale.objects.aggregate(total=Sum(F("quantity_kg") * F("price_per_kg")))["total"] or 0
        total_expenses = Expense.objects.aggregate(total=Sum("amount"))["total"] or 0
        net_profit = total_revenue - total_expenses

        total_scans = DiseaseScan.objects.count()
        unhealthy_scans = DiseaseScan.objects.filter(is_healthy=False).count()
        open_weather_alerts = WeatherAlert.objects.filter(is_read=False).count()

        finance_chart = get_monthly_finance_series(farmer=None, num_months=6)
        crop_chart = get_crop_distribution_data(farmer=None)

        crops_by_status = list(
            CropCycle.objects.values("status").annotate(count=Count("id")).order_by("-count")
        )
        top_farmers_by_revenue = list(
            Sale.objects.values("farmer__username", "farmer__first_name", "farmer__last_name")
            .annotate(revenue=Sum(F("quantity_kg") * F("price_per_kg")))
            .order_by("-revenue")[:5]
        )
        recent_registered_farmers = Farmer.objects.filter(is_farmer=True).order_by("-created_at")[:5]

        ctx.update({
            "total_farmers": total_farmers,
            "total_farms": total_farms,
            "total_land_acres": total_land_acres,
            "total_crop_cycles": all_cycles.count(),
            "active_cycles_count": active_cycles.count(),
            "planted_acres": planted_acres,
            "total_sales": total_sales,
            "total_revenue": total_revenue,
            "total_expenses": total_expenses,
            "net_profit": net_profit,
            "total_scans": total_scans,
            "unhealthy_scans": unhealthy_scans,
            "open_weather_alerts": open_weather_alerts,
            "finance_chart": finance_chart,
            "crop_chart": crop_chart,
            "crops_by_status": crops_by_status,
            "top_farmers_by_revenue": top_farmers_by_revenue,
            "recent_registered_farmers": recent_registered_farmers,
        })
        return ctx


class SystemIntegrationsView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    """Admin diagnostics showing Live API vs Demo status without exposing secret values."""

    template_name = "dashboard/integrations.html"

    def test_func(self):
        return self.request.user.is_staff

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from django.conf import settings
        from pathlib import Path

        weather_live = bool(getattr(settings, "WEATHER_API_KEY", "").strip())
        ai_live = bool(getattr(settings, "AI_ASSISTANT_API_KEY", "").strip())
        smtp_live = "smtp" in getattr(settings, "EMAIL_BACKEND", "").lower() and bool(
            getattr(settings, "EMAIL_HOST_USER", "").strip()
        )
        twilio_live = bool(
            getattr(settings, "TWILIO_ACCOUNT_SID", "").strip()
            and getattr(settings, "TWILIO_AUTH_TOKEN", "").strip()
        )
        model_path = Path(settings.BASE_DIR) / "apps" / "disease" / "ml_models" / "crop_disease_model.h5"
        disease_ml_live = model_path.exists()
        db_engine = settings.DATABASES["default"]["ENGINE"].split(".")[-1]

        ctx["integrations"] = [
            {
                "name": "Live Weather Forecasts (Open-Meteo / OpenWeatherMap)",
                "env_var": "WEATHER_API_KEY (optional — Open-Meteo works live without a key)",
                "is_live": True,
                "mode_label": "Live OpenWeatherMap API" if weather_live else "Live Open-Meteo Real-Time API",
                "detail": "Fetches real-time temperature, humidity, rainfall, and 5-day forecasts per farm & district.",
            },
            {
                "name": "AI Farmer Assistant (LLM)",
                "env_var": "AI_ASSISTANT_API_KEY",
                "is_live": ai_live,
                "mode_label": "Live LLM Active" if ai_live else "Built-in Agronomy Rules Mode",
                "detail": "Answers crop, pest, and fertilizer Q&A in the Assistant module.",
            },
            {
                "name": "AI Disease Leaf Scanner",
                "env_var": "apps/disease/ml_models/crop_disease_model.h5",
                "is_live": disease_ml_live,
                "mode_label": "TensorFlow Model Loaded" if disease_ml_live else "Demo Heuristic Mode",
                "detail": "Analyzes uploaded leaf images for blight, rust, and bacterial spot.",
            },
            {
                "name": "Email Alerts (SMTP)",
                "env_var": "EMAIL_BACKEND, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD",
                "is_live": smtp_live,
                "mode_label": "Live SMTP Delivery" if smtp_live else "Console Log Backend",
                "detail": "Sends critical weather, scheme, and low-stock alerts by email.",
            },
            {
                "name": "SMS Alerts (Twilio)",
                "env_var": "TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM_NUMBER",
                "is_live": twilio_live,
                "mode_label": "Live SMS Configured" if twilio_live else "Not Configured (In-App Alerts Only)",
                "detail": "Optional SMS notifications to farmer mobile numbers.",
            },
        ]
        ctx["db_engine"] = db_engine
        ctx["debug_mode"] = settings.DEBUG
        return ctx
