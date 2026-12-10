from django.contrib import admin
from .models import Expense


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ("crop_cycle", "category", "amount", "date")
    list_filter = ("category",)
