from django.urls import path
from . import views

app_name = "irrigation"

urlpatterns = [
    path("", views.ScheduleListView.as_view(), name="schedule_list"),
    path("add/", views.ScheduleCreateView.as_view(), name="schedule_add"),
    path("<int:pk>/edit/", views.ScheduleUpdateView.as_view(), name="schedule_edit"),
    path("<int:pk>/delete/", views.ScheduleDeleteView.as_view(), name="schedule_delete"),
    path("<int:schedule_id>/log/", views.LogCreateView.as_view(), name="log_add"),
    path("history/", views.HistoryListView.as_view(), name="history"),
]
