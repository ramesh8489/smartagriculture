"""
Agricultural Market Price Intelligence Services.

Provides:
- Unit normalization (ensuring apples-to-apples comparison across Quintal, KG, Metric Ton).
- Trend calculations (percentage change, trend direction, moving stats).
- Strict data integrity policy: only actual recorded database observations are analyzed;
  estimates are clearly flagged, and no predictions/prices are invented.
- Alert dispatching for active farmer thresholds.
"""

from decimal import Decimal
from typing import List, Dict, Any, Optional
from datetime import date, timedelta
from django.db.models import Avg, Min, Max, Q
from .models import MarketPrice, PriceAlert, Market
from apps.crops.models import Crop


def calculate_price_trends(crop: Crop, market: Optional[Market] = None, days: int = 30) -> Dict[str, Any]:
    """
    Computes statistical trend metrics for a crop across actual saved market price observations.
    Never fabricates missing days or values.
    """
    qs = MarketPrice.objects.filter(crop=crop).select_related("market", "crop").order_by("date")
    if market:
        qs = qs.filter(market=market)

    if days > 0:
        start_cutoff = date.today() - timedelta(days=days)
        qs = qs.filter(date__gte=start_cutoff)

    records = list(qs)
    if not records:
        return {
            "has_data": False,
            "total_records": 0,
            "crop": crop,
            "market": market,
            "chart_labels": [],
            "chart_modal_prices": [],
            "chart_min_prices": [],
            "chart_max_prices": [],
            "chart_is_estimate": [],
            "current_modal_price": None,
            "previous_modal_price": None,
            "price_change": None,
            "price_change_percent": None,
            "trend_direction": "no_data",
            "period_min": None,
            "period_max": None,
            "period_avg": None,
            "period_spread": None,
            "records": [],
        }

    # Group by observation date
    chart_labels = [r.date.strftime("%d %b") for r in records]
    chart_modal = [float(r.modal_price_per_quintal) for r in records]
    chart_min = [float(r.min_price_per_quintal) for r in records]
    chart_max = [float(r.max_price_per_quintal) for r in records]
    chart_is_estimate = [r.is_estimate for r in records]

    current_price = records[-1].modal_price_per_quintal
    previous_price = records[-2].modal_price_per_quintal if len(records) > 1 else current_price

    price_change = current_price - previous_price
    price_change_percent = (
        round(float((price_change / previous_price) * 100), 2)
        if previous_price and previous_price > 0
        else 0.0
    )

    if price_change > Decimal("0.00"):
        trend_direction = "up"
    elif price_change < Decimal("0.00"):
        trend_direction = "down"
    else:
        trend_direction = "stable"

    all_modals = [r.modal_price_per_quintal for r in records]
    period_min = min(all_modals)
    period_max = max(all_modals)
    period_avg = round(sum(all_modals) / len(all_modals), 2)
    period_spread = period_max - period_min

    return {
        "has_data": True,
        "total_records": len(records),
        "crop": crop,
        "market": market,
        "chart_labels": chart_labels,
        "chart_modal_prices": chart_modal,
        "chart_min_prices": chart_min,
        "chart_max_prices": chart_max,
        "chart_is_estimate": chart_is_estimate,
        "current_modal_price": current_price,
        "current_modal_price_kg": records[-1].price_per_kg,
        "previous_modal_price": previous_price,
        "price_change": price_change,
        "price_change_percent": price_change_percent,
        "trend_direction": trend_direction,
        "period_min": period_min,
        "period_max": period_max,
        "period_avg": period_avg,
        "period_spread": period_spread,
        "latest_observation_date": records[-1].date,
        "latest_source": records[-1].source,
        "is_estimate": records[-1].is_estimate,
        "records": records,
    }


def compare_markets_for_crop(crop: Crop, state: Optional[str] = None) -> Dict[str, Any]:
    """
    Compares latest actual prices for a crop across all physical mandis.
    Normalizes units to ₹/Quintal and highlights best-selling opportunities.
    """
    qs = MarketPrice.objects.filter(crop=crop).select_related("market").order_by("-date")
    if state:
        qs = qs.filter(market__state__icontains=state)

    latest_per_market: Dict[int, MarketPrice] = {}
    for price in qs:
        if price.market_id not in latest_per_market:
            latest_per_market[price.market_id] = price

    rows = list(latest_per_market.values())
    if not rows:
        return {
            "has_data": False,
            "crop": crop,
            "rows": [],
            "best_mandi": None,
            "lowest_mandi": None,
            "price_spread": None,
        }

    # Sort descending by modal price per quintal
    rows.sort(key=lambda x: x.modal_price_per_quintal, reverse=True)

    best_mandi = rows[0]
    lowest_mandi = rows[-1]
    price_spread = best_mandi.modal_price_per_quintal - lowest_mandi.modal_price_per_quintal

    return {
        "has_data": True,
        "crop": crop,
        "rows": rows,
        "best_mandi": best_mandi,
        "lowest_mandi": lowest_mandi,
        "price_spread": price_spread,
        "total_markets": len(rows),
    }


def evaluate_active_price_alerts_for_price(market_price: MarketPrice) -> int:
    """
    Checks all active alerts matching this crop/market observation.
    Triggers notifications for any satisfied thresholds.
    Returns number of alerts triggered.
    """
    alerts = PriceAlert.objects.filter(
        crop=market_price.crop,
        is_active=True,
    ).filter(Q(market=market_price.market) | Q(market__isnull=True))

    triggered_count = 0
    for alert in alerts:
        if alert.evaluate_against_price(market_price):
            triggered_count += 1
    return triggered_count
