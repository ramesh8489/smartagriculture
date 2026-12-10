from django.contrib import admin
from .models import Supplier, InventoryItem, StockTransaction


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "contact_person", "phone", "farmer", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("name", "contact_person", "phone", "gst_number")


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = (
        "name", "category", "farmer", "unit", "current_stock",
        "minimum_threshold", "reorder_quantity", "stock_status", "unit_cost_estimate"
    )
    list_filter = ("category", "unit")
    search_fields = ("name", "sku", "storage_location")


@admin.register(StockTransaction)
class StockTransactionAdmin(admin.ModelAdmin):
    list_display = (
        "item", "transaction_type", "quantity", "unit_price",
        "total_cost", "date", "farmer", "supplier", "crop_cycle"
    )
    list_filter = ("transaction_type", "date")
    search_fields = ("item__name", "invoice_number", "batch_number", "purpose")
