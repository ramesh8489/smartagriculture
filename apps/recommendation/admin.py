from django.contrib import admin
from .models import RecommendationRequest


@admin.register(RecommendationRequest)
class RecommendationRequestAdmin(admin.ModelAdmin):
    list_display = ("farmer", "soil_type", "season", "top_result", "requested_at")
    list_filter = ("soil_type",)
