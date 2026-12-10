from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView, UpdateView, ListView, DeleteView, DetailView
)

from .forms import FarmerRegistrationForm, FarmerProfileForm, FarmForm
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


# Directory of farmers: Restricted to Agriculture Officers and Administrators
class FarmerDirectoryView(OfficerRequiredMixin, ListView):
    model = Farmer
    template_name = "farmers/farmer_directory.html"
    context_object_name = "farmers"
    paginate_by = 20

    def get_queryset(self):
        qs = Farmer.objects.filter(is_farmer=True).order_by("-created_at")
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(
                Q(username__icontains=q)
                | Q(first_name__icontains=q)
                | Q(last_name__icontains=q)
                | Q(phone_number__icontains=q)
                | Q(district__icontains=q)
            )
        return qs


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
