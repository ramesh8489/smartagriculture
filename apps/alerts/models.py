from django.db import models
from apps.farmers.models import Farmer


class Notification(models.Model):
    """Unified notification feed — weather, disease, irrigation and market alerts all land here."""

    TYPE_CHOICES = [
        ("weather", "Weather"), ("disease", "Disease"), ("irrigation", "Irrigation"),
        ("market", "Market Price"), ("inventory", "Inventory"), ("system", "System"),
    ]
    SEVERITY_CHOICES = [("info", "Info"), ("warning", "Warning"), ("critical", "Critical")]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="notifications")
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES, default="info")
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.notification_type}] {self.title}"


def notify(farmer, notification_type, title, message, severity="info"):
    """Small helper other apps can import to push a notification without boilerplate.

    On "critical" severity, also emails the farmer (uses EMAIL_BACKEND from
    settings.py — console output by default, real SMTP once configured).
    To add SMS too: fill in the TWILIO_* settings and call the Twilio API
    here the same way send_mail is used below.
    """
    notification = Notification.objects.create(
        farmer=farmer, notification_type=notification_type,
        title=title, message=message, severity=severity,
    )

    if severity == "critical" and farmer.email:
        try:
            from django.core.mail import send_mail
            from django.conf import settings
            send_mail(
                subject=f"[Farm Alert] {title}",
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[farmer.email],
                fail_silently=True,
            )
        except Exception:
            pass  # never let a notification failure break the calling request

    return notification
