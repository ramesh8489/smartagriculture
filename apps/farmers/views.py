from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db.models import Q, Count
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import (
    CreateView, UpdateView, ListView, DeleteView, DetailView
)

from .forms import FarmerRegistrationForm, FarmerProfileForm, FarmForm, AdminUserCreateForm
from .models import Farmer, Farm, AuditLog, log_activity
from .permissions import (
    get_client_ip, OfficerRequiredMixin, AdminRequiredMixin, RoleRequiredMixin
)


class FarmerRegisterView(CreateView):
    model = Farmer
    form_class = FarmerRegistrationForm
    template_name = "farmers/register.html"
    success_url = reverse_lazy("farmers:login")

    def form_valid(self, form):
        form.instance.role = "farmer"
        form.instance.is_farmer = True
        response = super().form_valid(form)
        log_activity(
            user=self.object,
            action="CREATE",
            model_name="Farmer",
            object_id=self.object.pk,
            object_repr=self.object.username,
            details=f"New user registration from district: {self.object.district or 'N/A'}",
            ip_address=get_client_ip(self.request),
        )
        messages.success(self.request, "Registration successful! Please log in.")
        return response


class FarmerLoginView(LoginView):
    template_name = "farmers/login.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        user = self.request.user
        log_activity(
            user=user,
            action="LOGIN",
            model_name="Farmer",
            object_id=user.pk,
            object_repr=user.username,
            details=f"Successful login via web interface (Role: {user.role_label})",
            ip_address=get_client_ip(self.request),
        )
        return response


class FarmerLogoutView(LogoutView):
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            log_activity(
                user=request.user,
                action="LOGOUT",
                model_name="Farmer",
                object_id=request.user.pk,
                object_repr=request.user.username,
                details="User logged out",
                ip_address=get_client_ip(request),
            )
        return super().dispatch(request, *args, **kwargs)


class ProfileView(LoginRequiredMixin, DetailView):
    model = Farmer
    template_name = "farmers/profile.html"
    context_object_name = "farmer"

    def get_object(self):
        return self.request.user


class ProfileEditView(LoginRequiredMixin, UpdateView):
    model = Farmer
    form_class = FarmerProfileForm
    template_name = "farmers/profile_edit.html"
    success_url = reverse_lazy("farmers:profile")

    def get_object(self):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Profile updated successfully.")
        response = super().form_valid(form)
        log_activity(
            user=self.request.user,
            action="UPDATE",
            model_name="Farmer",
            object_id=self.object.pk,
            object_repr=self.object.username,
            details="Profile details updated",
            ip_address=get_client_ip(self.request),
        )
        return response


class FarmListView(LoginRequiredMixin, ListView):
    model = Farm
    template_name = "farmers/farm_list.html"
    context_object_name = "farms"

    def get_queryset(self):
        # Farmers see only their own farms. Officers can view all supervised farms.
        user = self.request.user
        if getattr(user, "is_officer_user", False):
            return Farm.objects.all().select_related("farmer").order_by("-created_at")
        return Farm.objects.filter(farmer=user)


class FarmCreateView(LoginRequiredMixin, CreateView):
    model = Farm
    form_class = FarmForm
    template_name = "farmers/farm_form.html"
    success_url = reverse_lazy("farmers:farm_list")

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        response = super().form_valid(form)
        log_activity(
            user=self.request.user,
            action="CREATE",
            model_name="Farm",
            object_id=self.object.pk,
            object_repr=self.object.name,
            details=f"Created farm {self.object.name} ({self.object.area_in_acres} acres)",
            ip_address=get_client_ip(self.request),
        )
        messages.success(self.request, "Farm added successfully.")
        return response


class FarmUpdateView(LoginRequiredMixin, UpdateView):
    model = Farm
    form_class = FarmForm
    template_name = "farmers/farm_form.html"
    success_url = reverse_lazy("farmers:farm_list")

    def get_queryset(self):
        # Strict ownership check: Only owning farmer or admin can update farm
        user = self.request.user
        if getattr(user, "is_admin_user", False):
            return Farm.objects.all()
        return Farm.objects.filter(farmer=user)

    def form_valid(self, form):
        messages.success(self.request, "Farm updated successfully.")
        response = super().form_valid(form)
        log_activity(
            user=self.request.user,
            action="UPDATE",
            model_name="Farm",
            object_id=self.object.pk,
            object_repr=self.object.name,
            details="Farm details updated",
            ip_address=get_client_ip(self.request),
        )
        return response


class FarmDeleteView(LoginRequiredMixin, DeleteView):
    model = Farm
    template_name = "farmers/farm_confirm_delete.html"
    success_url = reverse_lazy("farmers:farm_list")

    def get_queryset(self):
        # Strict ownership check: Only owning farmer or admin can delete farm
        user = self.request.user
        if getattr(user, "is_admin_user", False):
            return Farm.objects.all()
        return Farm.objects.filter(farmer=user)

    def post(self, request, *args, **kwargs):
        farm = self.get_object()
        farm_name = farm.name
        farm_pk = farm.pk
        response = super().post(request, *args, **kwargs)
        log_activity(
            user=request.user,
            action="DELETE",
            model_name="Farm",
            object_id=farm_pk,
            object_repr=farm_name,
            details="Farm record deleted",
            ip_address=get_client_ip(request),
        )
        messages.success(request, f"Farm '{farm_name}' deleted.")
        return response


# Directory of farmers & Admin User/Role Management
class FarmerDirectoryView(OfficerRequiredMixin, ListView):
    model = Farmer
    template_name = "farmers/farmer_directory.html"
    context_object_name = "farmers"
    paginate_by = 20

    def get_queryset(self):
        user = self.request.user
        if getattr(user, "is_admin_user", False):
            qs = Farmer.objects.all()
        else:
            qs = Farmer.objects.filter(is_farmer=True)

        qs = qs.annotate(farm_count=Count("farms")).order_by("-created_at")

        q = self.request.GET.get("q", "").strip()
        role_filter = self.request.GET.get("role", "").strip()
        status_filter = self.request.GET.get("status", "").strip()

        if q:
            qs = qs.filter(
                Q(username__icontains=q)
                | Q(first_name__icontains=q)
                | Q(last_name__icontains=q)
                | Q(email__icontains=q)
                | Q(phone_number__icontains=q)
                | Q(district__icontains=q)
            )
        if getattr(user, "is_admin_user", False) and role_filter in {"farmer", "officer", "admin"}:
            qs = qs.filter(role=role_filter)
        if status_filter == "active":
            qs = qs.filter(is_active=True)
        elif status_filter == "inactive":
            qs = qs.filter(is_active=False)

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        is_admin = getattr(self.request.user, "is_admin_user", False)
        base_qs = Farmer.objects.all() if is_admin else Farmer.objects.filter(is_farmer=True)
        ctx.update({
            "is_admin_manager": is_admin,
            "role_choices": Farmer.ROLE_CHOICES,
            "current_q": self.request.GET.get("q", ""),
            "current_role": self.request.GET.get("role", ""),
            "current_status": self.request.GET.get("status", ""),
            "total_users": base_qs.count(),
            "farmer_count": base_qs.filter(role="farmer").count(),
            "officer_count": base_qs.filter(role="officer").count(),
            "admin_count": base_qs.filter(role="admin").count(),
            "active_count": base_qs.filter(is_active=True).count(),
        })
        return ctx


class AdminUserCreateView(AdminRequiredMixin, CreateView):
    """Allows administrators to create a new Farmer, Agriculture Officer, or Admin."""

    model = Farmer
    form_class = AdminUserCreateForm
    template_name = "farmers/admin_user_form.html"
    success_url = reverse_lazy("farmers:directory")

    def form_valid(self, form):
        response = super().form_valid(form)
        log_activity(
            user=self.request.user,
            action="CREATE",
            model_name="Farmer",
            object_id=self.object.pk,
            object_repr=self.object.username,
            details=f"Admin created user with role '{self.object.role}'",
            ip_address=get_client_ip(self.request),
        )
        messages.success(
            self.request,
            f"Account '{self.object.username}' ({self.object.role_label}) created successfully.",
        )
        return response


class AdminUserRoleUpdateView(AdminRequiredMixin, View):
    """Updates a user's platform role (farmer/officer/admin) with self-lockout protection."""

    def post(self, request, pk):
        target = get_object_or_404(Farmer, pk=pk)
        new_role = request.POST.get("role", "").strip()
        valid_roles = {choice[0] for choice in Farmer.ROLE_CHOICES}

        if new_role not in valid_roles:
            messages.error(request, "Invalid role selected.")
            return redirect("farmers:directory")

        if target.pk == request.user.pk and new_role != "admin":
            messages.warning(request, "You cannot remove your own Administrator role.")
            return redirect("farmers:directory")

        if target.is_superuser and not request.user.is_superuser:
            messages.error(request, "Only a superuser can modify another superuser's role.")
            return redirect("farmers:directory")

        old_role = target.role
        target.role = new_role
        target.is_farmer = new_role == "farmer"
        if not target.is_superuser:
            target.is_staff = new_role == "admin"
        target.save(update_fields=["role", "is_farmer", "is_staff"])

        log_activity(
            user=request.user,
            action="UPDATE",
            model_name="Farmer",
            object_id=target.pk,
            object_repr=target.username,
            details=f"Role changed from '{old_role}' to '{new_role}'",
            ip_address=get_client_ip(request),
        )
        messages.success(request, f"Updated '{target.username}' role to {target.role_label}.")
        return redirect("farmers:directory")


class AdminUserToggleActiveView(AdminRequiredMixin, View):
    """Activates or deactivates a user account safely."""

    def post(self, request, pk):
        target = get_object_or_404(Farmer, pk=pk)

        if target.pk == request.user.pk:
            messages.warning(request, "You cannot deactivate your own active account.")
            return redirect("farmers:directory")

        if target.is_superuser and not request.user.is_superuser:
            messages.error(request, "Only a superuser can deactivate another superuser.")
            return redirect("farmers:directory")

        target.is_active = not target.is_active
        target.save(update_fields=["is_active"])
        state_label = "activated" if target.is_active else "deactivated"

        log_activity(
            user=request.user,
            action="SECURITY",
            model_name="Farmer",
            object_id=target.pk,
            object_repr=target.username,
            details=f"Account {state_label} by admin {request.user.username}",
            ip_address=get_client_ip(request),
        )
        messages.success(request, f"User '{target.username}' has been {state_label}.")
        return redirect("farmers:directory")


# Activity Audit Log View for Administrators and Agriculture Officers
class AuditLogListView(OfficerRequiredMixin, ListView):
    model = AuditLog
    template_name = "farmers/audit_log_list.html"
    context_object_name = "logs"
    paginate_by = 30

    def get_queryset(self):
        qs = AuditLog.objects.select_related("user").order_by("-timestamp")
        action = self.request.GET.get("action", "").strip()
        user_q = self.request.GET.get("user", "").strip()
        model_q = self.request.GET.get("model", "").strip()

        if action:
            qs = qs.filter(action=action)
        if user_q:
            qs = qs.filter(user__username__icontains=user_q)
        if model_q:
            qs = qs.filter(model_name__icontains=model_q)

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["actions"] = AuditLog.ACTION_CHOICES
        ctx["current_action"] = self.request.GET.get("action", "")
        ctx["current_user"] = self.request.GET.get("user", "")
        ctx["current_model"] = self.request.GET.get("model", "")
        return ctx
