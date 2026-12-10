from django.urls import path
from . import views

app_name = "recommendation"

urlpatterns = [
    path("", views.RecommendationView.as_view(), name="form"),
]
