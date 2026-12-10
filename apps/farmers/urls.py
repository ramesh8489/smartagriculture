from django.urls import path
from . import views

app_name = "farmers"

urlpatterns = [
    path("register/", views.FarmerRegisterView.as_view(), name="register"),
    path("login/", views.FarmerLoginView.as_view(), name="login"),
    path("logout/", views.FarmerLogoutView.as_view(), name="logout"),
    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("profile/edit/", views.ProfileEditView.as_view(), name="profile_edit"),
    path("directory/", views.FarmerDirectoryView.as_view(), name="directory"),
    path("directory/create/", views.AdminUserCreateView.as_view(), name="admin_user_create"),
    path("directory/<int:pk>/role/", views.AdminUserRoleUpdateView.as_view(), name="admin_user_role"),
    path("directory/<int:pk>/toggle-active/", views.AdminUserToggleActiveView.as_view(), name="admin_user_toggle_active"),
    path("audit-logs/", views.AuditLogListView.as_view(), name="audit_logs"),

    path("farms/", views.FarmListView.as_view(), name="farm_list"),
    path("farms/add/", views.FarmCreateView.as_view(), name="farm_add"),
    path("farms/<int:pk>/edit/", views.FarmUpdateView.as_view(), name="farm_edit"),
    path("farms/<int:pk>/delete/", views.FarmDeleteView.as_view(), name="farm_delete"),
]
