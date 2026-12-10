from django.urls import path
from . import views

app_name = "alerts"

urlpatterns = [
    path("", views.NotificationListView.as_view(), name="list"),
    path("<int:pk>/read/", views.MarkReadView.as_view(), name="mark_read"),
    path("<int:pk>/delete/", views.DeleteNotificationView.as_view(), name="delete"),
    path("read-all/", views.MarkAllReadView.as_view(), name="mark_all_read"),
    path("clear-read/", views.ClearReadNotificationsView.as_view(), name="clear_read"),
]
