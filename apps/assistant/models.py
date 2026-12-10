from django.db import models
from apps.farmers.models import Farmer


class Conversation(models.Model):
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name="assistant_conversations")
    title = models.CharField(max_length=150, default="New conversation")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.farmer})"


class Message(models.Model):
    ROLE_CHOICES = [("user", "Farmer"), ("assistant", "AI Assistant")]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"[{self.role}] {self.content[:50]}"
