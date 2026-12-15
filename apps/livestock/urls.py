from django.urls import path
from . import views

app_name = "livestock"

urlpatterns = [
    path("", views.LivestockHubView.as_view(), name="hub"),
    path("species/<slug:species>/", views.SpeciesWorkspaceView.as_view(), name="species"),
    path("groups/add/", views.LivestockGroupCreateView.as_view(), name="group_add"),
    path("groups/<int:pk>/delete/", views.LivestockGroupDeleteView.as_view(), name="group_delete"),
    path("animals/add/", views.AnimalRecordCreateView.as_view(), name="animal_add"),
    path("animals/<int:pk>/edit/", views.AnimalRecordUpdateView.as_view(), name="animal_edit"),
    path("yield/add/", views.DailyYieldLogCreateView.as_view(), name="yield_add"),
    path("breeding/add/", views.BreedingRecordCreateView.as_view(), name="breeding_add"),
    path("breeding/<int:pk>/complete/", views.BreedingRecordCompleteView.as_view(), name="breeding_complete"),
    path("vaccines/add/", views.VaccinationCreateView.as_view(), name="vaccine_add"),
    path("vaccines/<int:pk>/complete/", views.VaccinationCompleteView.as_view(), name="vaccine_complete"),
    path("sales/add/", views.LivestockSaleCreateView.as_view(), name="sale_add"),

    # Bulk Grow-Out Batch & Daily P&L Tracker
    path("batches/", views.BatchListView.as_view(), name="batch_list"),
    path("batches/add/", views.BatchCreateView.as_view(), name="batch_add"),
    path("batches/<int:pk>/", views.BatchDetailView.as_view(), name="batch_detail"),
    path("batches/<int:pk>/sell/", views.BatchCloseSaleView.as_view(), name="batch_sell"),
]
