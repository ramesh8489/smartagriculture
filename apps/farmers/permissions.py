from functools import wraps
from django.core.exceptions import PermissionDenied
from django.contrib.auth.mixins import AccessMixin
from django.shortcuts import redirect


def get_client_ip(request):
    """Safely extracts client IP address, handling proxy headers."""
    if not request:
        return None
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


class RoleRequiredMixin(AccessMixin):
    """Verify that the current user is authenticated and possesses one of the allowed roles."""

    allowed_roles = ["farmer", "officer", "admin"]

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        user = request.user
        is_admin = getattr(user, "is_admin_user", False) or user.is_staff or user.is_superuser
        is_officer = getattr(user, "is_officer_user", False) or is_admin
        current_role = getattr(user, "role", "farmer")

        # Admins always have access
        if is_admin:
            return super().dispatch(request, *args, **kwargs)

        if "officer" in self.allowed_roles and is_officer:
            return super().dispatch(request, *args, **kwargs)

        if current_role in self.allowed_roles:
            return super().dispatch(request, *args, **kwargs)

        raise PermissionDenied("You do not have permission to access this agricultural module.")


class OfficerRequiredMixin(RoleRequiredMixin):
    """Restricts view to Agriculture Officers and Administrators."""
    allowed_roles = ["officer", "admin"]


class AdminRequiredMixin(RoleRequiredMixin):
    """Restricts view exclusively to Administrators."""
    allowed_roles = ["admin"]


class FarmerOwnershipMixin:
    """
    Enforces strict data ownership isolation:
    - Standard farmers can only access records where `farmer == request.user`.
    - Agriculture officers and admins can access supervised farmer records.
    """

    farmer_field_name = "farmer"

    def filter_by_owner(self, queryset):
        user = self.request.user
        if not user.is_authenticated:
            return queryset.none()

        is_officer = getattr(user, "is_officer_user", False) or user.is_staff or user.is_superuser
        if is_officer:
            return queryset

        filter_kwargs = {self.farmer_field_name: user}
        return queryset.filter(**filter_kwargs)


def officer_required(view_func):
    """Decorator for views requiring Agriculture Officer or Admin role."""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("farmers:login")
        user = request.user
        is_officer = getattr(user, "is_officer_user", False) or user.is_staff or user.is_superuser
        if not is_officer:
            raise PermissionDenied("Agriculture Officer credentials required.")
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def admin_required(view_func):
    """Decorator for views requiring Administrator role."""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("farmers:login")
        user = request.user
        is_admin = getattr(user, "is_admin_user", False) or user.is_staff or user.is_superuser
        if not is_admin:
            raise PermissionDenied("Administrator credentials required.")
        return view_func(request, *args, **kwargs)
    return _wrapped_view
