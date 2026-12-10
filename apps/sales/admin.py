from django.contrib import admin
from .models import Buyer, Sale, Invoice


@admin.register(Buyer)
class BuyerAdmin(admin.ModelAdmin):
    list_display = ("name", "farmer", "company_name", "phone_number", "email", "created_at")
    search_fields = ("name", "company_name", "phone_number")
    list_filter = ("created_at",)


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "farmer",
        "crop",
        "buyer",
        "quantity_kg",
        "price_per_kg",
        "total_amount",
        "amount_paid",
        "balance_due",
        "payment_status",
        "sale_date",
    )
    list_filter = ("payment_status", "crop", "sale_date")
    search_fields = ("crop__name", "buyer__name", "farmer__username")
    date_hierarchy = "sale_date"


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ("invoice_number", "sale", "generated_at")
    search_fields = ("invoice_number", "sale__buyer__name")
