from django.contrib.auth.models import AbstractUser
from django.db import models
from .validators import validate_profile_photo, safe_profile_photo_upload_path


class Farmer(AbstractUser):
    """
    Custom user model representing a Farmer, Agriculture Extension Officer,
    or System Administrator.
    """

    ROLE_CHOICES = [
        ("farmer", "Farmer"),
        ("officer", "Agriculture Officer"),
        ("admin", "Administrator"),
    ]

    phone_number = models.CharField(max_length=15, blank=True)
    profile_photo = models.ImageField(
        upload_to=safe_profile_photo_upload_path,
        blank=True,
        null=True,
        validators=[validate_profile_photo],
        help_text="Secure photo upload (JPG/PNG/WEBP, max 5 MB)"
    )
    address = models.TextField(blank=True)
    district = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)
    date_of_birth = models.DateField(blank=True, null=True)
    aadhaar_number = models.CharField(max_length=12, blank=True, help_text="Optional, for subsidy schemes")
    is_farmer = models.BooleanField(default=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="farmer")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["username"]
        indexes = [
            models.Index(fields=["role"]),
            models.Index(fields=["district", "state"]),
        ]

    def __str__(self):
        full = self.get_full_name()
        return f"{full} ({self.get_role_display()})" if full else f"{self.username} ({self.get_role_display()})"

    @property
    def is_admin_user(self):
        return self.is_superuser or self.is_staff or self.role == "admin"

    @property
    def is_officer_user(self):
        return self.role == "officer" or self.is_admin_user

    @property
    def is_farmer_user(self):
        return self.role == "farmer" and not (self.is_staff or self.is_superuser)

    @property
    def role_label(self):
        if self.is_admin_user:
            return "Administrator"
        if self.role == "officer":
            return "Agriculture Officer"
        return "Farmer"

    @property
    def total_farms(self):
        return self.farms.count()

    @property
    def total_land_area(self):
        return sum(f.area_in_acres for f in self.farms.all())


class Farm(models.Model):
    """A single piece of land / farm owned by a farmer. A farmer can have many."""

    SOIL_CHOICES = [
        ("alluvial", "Alluvial"),
        ("black", "Black (Regur)"),
        ("red", "Red"),
        ("laterite", "Laterite"),
        ("sandy", "Sandy"),
        ("clay", "Clay"),
        ("loamy", "Loamy"),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="farms")
    name = models.CharField(max_length=150, help_text="e.g. North Field, Home Farm")
    area_in_acres = models.DecimalField(max_digits=8, decimal_places=2)
    soil_type = models.CharField(max_length=20, choices=SOIL_CHOICES, default="loamy")
    village = models.CharField(max_length=100, blank=True)
    district = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    survey_number = models.CharField(max_length=50, blank=True)
    is_irrigated = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["farmer", "name"]),
            models.Index(fields=["district"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.area_in_acres} acres) - {self.farmer.username}"


class AuditLog(models.Model):
    """
    Security and activity audit ledger tracking all critical user operations,
    data mutations, report generations, and administrative actions.
    """

    ACTION_CHOICES = [
        ("LOGIN", "User Login"),
        ("LOGOUT", "User Logout"),
        ("CREATE", "Record Created"),
        ("UPDATE", "Record Updated"),
        ("DELETE", "Record Deleted"),
        ("EXPORT", "Data Exported"),
        ("DIAGNOSE", "Disease Diagnosis"),
        ("REVIEW", "Officer Review / Advisory"),
        ("SECURITY", "Security Alert / Event"),
    ]

    user = models.ForeignKey(
        Farmer, on_delete=models.SET_NULL, null=True, blank=True, related_name="audit_logs"
    )
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    model_name = models.CharField(max_length=100, blank=True, help_text="Target entity (e.g. CropCycle, Sale, Inventory)")
    object_id = models.CharField(max_length=100, blank=True, help_text="Primary key of modified record")
    object_repr = models.CharField(max_length=200, blank=True, help_text="Brief human-readable representation")
    details = models.TextField(blank=True, help_text="Operation metadata or changed attributes")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]
        indexes = [
            models.Index(fields=["user", "action"]),
            models.Index(fields=["model_name", "object_id"]),
            models.Index(fields=["timestamp"]),
        ]

    def __str__(self):
        username = self.user.username if self.user else "Anonymous/System"
        return f"[{self.action}] {self.model_name}:{self.object_id} by {username} at {self.timestamp:%Y-%m-%d %H:%M}"


def log_activity(user, action, model_name="", object_id="", object_repr="", details="", ip_address=None):
    """Helper to record an audit log entry safely without interrupting the calling process."""
    try:
        user_instance = user if (user and hasattr(user, "is_authenticated") and user.is_authenticated) else None
        return AuditLog.objects.create(
            user=user_instance,
            action=action,
            model_name=model_name[:100],
            object_id=str(object_id)[:100] if object_id else "",
            object_repr=str(object_repr)[:200] if object_repr else "",
            details=details,
            ip_address=ip_address,
        )
    except Exception:
        return None
