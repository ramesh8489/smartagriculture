from django.db import models
from apps.farmers.models import Farmer, Farm


class RecommendationRequest(models.Model):
    """Logs each recommendation request — useful later for retraining a real model."""

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="recommendation_requests")
    farm = models.ForeignKey(Farm, on_delete=models.SET_NULL, null=True, blank=True)
    soil_type = models.CharField(max_length=20)
    season = models.CharField(max_length=50, blank=True)
    rainfall_mm = models.PositiveIntegerField(blank=True, null=True)
    top_result = models.CharField(max_length=100, blank=True)
    requested_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-requested_at"]

    def __str__(self):
        return f"{self.farmer} - {self.soil_type}/{self.season} -> {self.top_result}"
