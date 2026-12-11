from django.contrib import admin
from .models import GovernmentScheme, SchemeApplication


@admin.register(GovernmentScheme)
class GovernmentSchemeAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "category", "provider", "max_benefit_amount", "is_active")
    list_filter = ("category", "is_active", "provider")
    search_fields = ("code", "title", "provider", "benefit_summary")


@admin.register(SchemeApplication)
class SchemeApplicationAdmin(admin.ModelAdmin):
    list_display = ("scheme", "farmer", "farm", "requested_amount", "status", "applied_at")
    list_filter = ("status", "scheme")
    search_fields = ("farmer__username", "scheme__code", "scheme__title")
