from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Farmer, Farm, AuditLog


@admin.register(Farmer)
class FarmerAdmin(UserAdmin):
    list_display = ("username", "get_full_name", "role", "email", "phone_number", "district", "is_staff", "created_at")
    list_filter = ("role", "is_staff", "is_active", "district", "state")
    search_fields = ("username", "first_name", "last_name", "email", "phone_number")
    fieldsets = UserAdmin.fieldsets + (
        ("Farmer & Role Details", {
            "fields": ("role", "phone_number", "profile_photo", "address", "district", "state",
                       "pincode", "date_of_birth", "aadhaar_number", "is_farmer")
        }),
    )

    def get_full_name(self, obj):
        return obj.get_full_name()
    get_full_name.short_description = "Name"


@admin.register(Farm)
class FarmAdmin(admin.ModelAdmin):
    list_display = ("name", "farmer", "area_in_acres", "soil_type", "village", "district", "is_irrigated")
    list_filter = ("soil_type", "is_irrigated", "district", "state")
    search_fields = ("name", "farmer__username", "village", "survey_number")


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("timestamp", "action", "user", "model_name", "object_id", "object_repr", "ip_address")
    list_filter = ("action", "model_name", "timestamp")
    search_fields = ("user__username", "model_name", "object_id", "object_repr", "details", "ip_address")
    readonly_fields = ("timestamp", "user", "action", "model_name", "object_id", "object_repr", "details", "ip_address")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
