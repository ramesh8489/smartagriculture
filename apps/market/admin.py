from django.contrib import admin
from .models import Market, MarketPrice, PriceAlert


@admin.register(Market)
class MarketAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "district", "state", "market_type")
    list_filter = ("state", "market_type")
    search_fields = ("name", "location", "district")


@admin.register(MarketPrice)
class MarketPriceAdmin(admin.ModelAdmin):
    list_display = (
        "crop",
        "market",
        "date",
        "modal_price_per_quintal",
        "min_price_per_quintal",
        "max_price_per_quintal",
        "source",
        "is_estimate",
    )
    list_filter = ("crop", "market", "is_estimate", "unit")
    search_fields = ("crop__name", "market__name", "source")
    date_hierarchy = "date"


@admin.register(PriceAlert)
class PriceAlertAdmin(admin.ModelAdmin):
    list_display = ("farmer", "crop", "market", "target_price", "unit", "condition", "is_active", "triggered")
    list_filter = ("condition", "is_active", "triggered", "unit")
    search_fields = ("farmer__username", "crop__name")
