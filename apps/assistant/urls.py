from django.urls import path
from . import views

app_name = "assistant"

urlpatterns = [
    path("", views.ConversationListView.as_view(), name="list"),
    path("new/", views.NewConversationView.as_view(), name="new"),
    path("<int:pk>/", views.ConversationDetailView.as_view(), name="detail"),
    path("<int:pk>/ask/", views.AskInConversationView.as_view(), name="ask"),
]
