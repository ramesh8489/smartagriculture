from django.db import models
from apps.farmers.models import Farmer, Farm


class GovernmentScheme(models.Model):
    CATEGORY_CHOICES = [
        ("income_support", "Income Support"),
        ("insurance", "Crop Insurance"),
        ("subsidy", "Equipment & Input Subsidy"),
        ("irrigation", "Micro-Irrigation Subsidy"),
        ("credit", "Low-Interest Agri Credit"),
    ]

    title = models.CharField(max_length=200)
    code = models.CharField(max_length=40, unique=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="subsidy")
    provider = models.CharField(max_length=120, default="Government of India")
    benefit_summary = models.CharField(max_length=255)
    max_benefit_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    eligibility_criteria = models.TextField()
    required_documents = models.TextField(blank=True)
    official_url = models.URLField(blank=True)
    deadline = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return f"{self.code} - {self.title}"


class SchemeApplication(models.Model):
    STATUS_CHOICES = [
        ("submitted", "Submitted"),
        ("under_review", "Under Review"),
        ("approved", "Approved"),
        ("disbursed", "Disbursed"),
        ("rejected", "Rejected"),
    ]

    scheme = models.ForeignKey(GovernmentScheme, on_delete=models.CASCADE, related_name="applications")
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="scheme_applications")
    farm = models.ForeignKey(Farm, on_delete=models.SET_NULL, null=True, blank=True, related_name="scheme_applications")
    requested_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="submitted")
    reviewer = models.ForeignKey(
        Farmer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_scheme_applications",
    )
    review_remarks = models.TextField(blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-applied_at"]

    def __str__(self):
        return f"{self.farmer.username} -> {self.scheme.code} ({self.get_status_display()})"
