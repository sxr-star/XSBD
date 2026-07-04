from django.urls import path
from .views import (
    AIChatView, FAQListView, FAQDetailView,
    ConversationHistoryView, FeedbackView, EscalateView, AIStatisticsView
)

urlpatterns = [
    path('chat/', AIChatView.as_view(), name='ai_chat'),
    path('faqs/', FAQListView.as_view(), name='faq_list'),
    path('faqs/<int:pk>/', FAQDetailView.as_view(), name='faq_detail'),
    path('conversations/', ConversationHistoryView.as_view(), name='conversation_history'),
    path('feedback/', FeedbackView.as_view(), name='ai_feedback'),
    path('escalate/', EscalateView.as_view(), name='ai_escalate'),
    path('statistics/', AIStatisticsView.as_view(), name='ai_statistics'),
]