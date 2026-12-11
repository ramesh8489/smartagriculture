from django.urls import path
from . import views

app_name = "schemes"

urlpatterns = [
    path("", views.SchemeListView.as_view(), name="list"),
    path("add/", views.SchemeCreateView.as_view(), name="add"),
    path("<int:pk>/apply/", views.SchemeApplyView.as_view(), name="apply"),
    path("applications/<int:pk>/review/", views.SchemeApplicationReviewView.as_view(), name="review"),
]
