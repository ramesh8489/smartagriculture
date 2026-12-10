def alerts_context(request):
    """
    Provides unread notifications count and user role indicators to all templates.
    """
    if not request.user.is_authenticated:
        return {
            "unread_alerts_count": 0,
            "user_role": "anonymous",
            "is_admin_user": False,
            "is_officer_user": False,
        }

    from .models import Notification

    unread_count = Notification.objects.filter(
        farmer=request.user, is_read=False
    ).count()

    is_admin = getattr(request.user, "is_admin_user", False) or request.user.is_staff or request.user.is_superuser
    is_officer = getattr(request.user, "is_officer_user", False) or is_admin

    return {
        "unread_alerts_count": unread_count,
        "user_role": getattr(request.user, "role", "farmer"),
        "is_admin_user": is_admin,
        "is_officer_user": is_officer,
    }
