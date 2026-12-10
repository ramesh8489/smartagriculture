from django.urls import path
from . import views

app_name = "crops"

urlpatterns = [
    # Catalog
    path("catalog/", views.CropCatalogView.as_view(), name="catalog"),
    path("catalog/<int:pk>/", views.CropDetailView.as_view(), name="crop_detail"),

    # Cycles
    path("cycles/", views.CropCycleListView.as_view(), name="cycle_list"),
    path("cycles/add/", views.CropCycleCreateView.as_view(), name="cycle_add"),
    path("cycles/<int:pk>/", views.CropCycleDetailView.as_view(), name="cycle_detail"),
    path("cycles/<int:pk>/edit/", views.CropCycleUpdateView.as_view(), name="cycle_edit"),
    path("cycles/<int:pk>/delete/", views.CropCycleDeleteView.as_view(), name="cycle_delete"),

    # Cultivation Tasks & Reminders
    path("tasks/", views.UpcomingTasksListView.as_view(), name="task_list"),
    path("cycles/<int:cycle_id>/tasks/add/", views.CultivationTaskCreateView.as_view(), name="task_add"),
    path("tasks/<int:pk>/toggle/", views.CultivationTaskToggleView.as_view(), name="task_toggle"),
    path("tasks/<int:pk>/delete/", views.CultivationTaskDeleteView.as_view(), name="task_delete"),

    # Fertilizer & Pesticide Inputs
    path("cycles/<int:cycle_id>/inputs/add/", views.CropInputApplicationCreateView.as_view(), name="input_add"),
    path("inputs/<int:pk>/delete/", views.CropInputApplicationDeleteView.as_view(), name="input_delete"),

    # Growth Stages
    path("stages/<int:pk>/toggle/", views.CropStageToggleView.as_view(), name="stage_toggle"),

    # Crop Rotation Timeline
    path("farms/<int:farm_id>/rotation/", views.FarmCropRotationView.as_view(), name="farm_rotation"),
]
