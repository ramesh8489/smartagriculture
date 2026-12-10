from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.generic import ListView, DetailView, View

from .models import Conversation, Message
from .ai_service import ask_assistant


class ConversationListView(LoginRequiredMixin, ListView):
    model = Conversation
    template_name = "assistant/conversation_list.html"
    context_object_name = "conversations"

    def get_queryset(self):
        return Conversation.objects.filter(farmer=self.request.user)


class ConversationDetailView(LoginRequiredMixin, DetailView):
    model = Conversation
    template_name = "assistant/conversation_detail.html"
    context_object_name = "conversation"

    def get_queryset(self):
        return Conversation.objects.filter(farmer=self.request.user)


class NewConversationView(LoginRequiredMixin, View):
    def post(self, request):
        question = request.POST.get("question", "").strip()
        if not question:
            return redirect(reverse("assistant:list"))

        conversation = Conversation.objects.create(
            farmer=request.user, title=question[:60]
        )
        Message.objects.create(conversation=conversation, role="user", content=question)
        answer = ask_assistant(question)
        Message.objects.create(conversation=conversation, role="assistant", content=answer)
        return redirect(reverse("assistant:detail", kwargs={"pk": conversation.pk}))


class AskInConversationView(LoginRequiredMixin, View):
    def post(self, request, pk):
        conversation = get_object_or_404(Conversation, pk=pk, farmer=request.user)
        question = request.POST.get("question", "").strip()
        if question:
            history = [{"role": m.role, "content": m.content} for m in conversation.messages.all()]
            Message.objects.create(conversation=conversation, role="user", content=question)
            answer = ask_assistant(question, conversation_history=history)
            Message.objects.create(conversation=conversation, role="assistant", content=answer)
        return redirect(reverse("assistant:detail", kwargs={"pk": conversation.pk}))
