from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.generic import ListView, View

from .models import Notification


class NotificationListView(LoginRequiredMixin, ListView):
    """
    In-app notifications feed with read/unread filtering,
    type filtering, severity filtering, and pagination.
    """

    model = Notification
    template_name = "alerts/notification_list.html"
    context_object_name = "notifications"
    paginate_by = 20

    def get_queryset(self):
        qs = Notification.objects.filter(farmer=self.request.user)

        # Read/unread status filter
        status = self.request.GET.get("status", "").strip()
        if status == "unread":
            qs = qs.filter(is_read=False)
        elif status == "read":
            qs = qs.filter(is_read=True)

        # Type filter
        notif_type = self.request.GET.get("type", "").strip()
        if notif_type:
            qs = qs.filter(notification_type=notif_type)

        # Severity filter
        severity = self.request.GET.get("severity", "").strip()
        if severity:
            qs = qs.filter(severity=severity)

        return qs.order_by("-created_at")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        all_notifs = Notification.objects.filter(farmer=self.request.user)
        ctx["total_count"] = all_notifs.count()
        ctx["unread_count"] = all_notifs.filter(is_read=False).count()
        ctx["read_count"] = all_notifs.filter(is_read=True).count()
        ctx["types"] = Notification.TYPE_CHOICES
        ctx["severities"] = Notification.SEVERITY_CHOICES
        ctx["current_status"] = self.request.GET.get("status", "")
        ctx["current_type"] = self.request.GET.get("type", "")
        ctx["current_severity"] = self.request.GET.get("severity", "")
        return ctx


class MarkReadView(LoginRequiredMixin, View):
    def post(self, request, pk):
        notif = get_object_or_404(Notification, pk=pk, farmer=request.user)
        notif.is_read = True
        notif.save()
        messages.success(request, f"Alert '{notif.title}' marked as read.")
        return redirect(reverse("alerts:list"))


class MarkAllReadView(LoginRequiredMixin, View):
    def post(self, request):
        updated = Notification.objects.filter(farmer=request.user, is_read=False).update(is_read=True)
        messages.success(request, f"{updated} notification(s) marked as read.")
        return redirect(reverse("alerts:list"))


class DeleteNotificationView(LoginRequiredMixin, View):
    def post(self, request, pk):
        notif = get_object_or_404(Notification, pk=pk, farmer=request.user)
        notif.delete()
        messages.success(request, "Notification deleted.")
        return redirect(reverse("alerts:list"))


class ClearReadNotificationsView(LoginRequiredMixin, View):
    def post(self, request):
        deleted, _ = Notification.objects.filter(farmer=request.user, is_read=True).delete()
        messages.success(request, f"Cleared {deleted} read notification(s).")
        return redirect(reverse("alerts:list"))
