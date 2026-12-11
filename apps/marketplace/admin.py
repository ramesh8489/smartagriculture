from django.contrib import admin
from .models import HarvestListing, BuyerOrder


@admin.register(HarvestListing)
class HarvestListingAdmin(admin.ModelAdmin):
    list_display = ("title", "farmer", "crop", "available_quantity_kg", "price_per_kg", "status")
    list_filter = ("status", "quality_grade", "crop")


@admin.register(BuyerOrder)
class BuyerOrderAdmin(admin.ModelAdmin):
    list_display = ("listing", "buyer_name", "quantity_kg", "offered_price_per_kg", "status", "created_at")
    list_filter = ("status",)
