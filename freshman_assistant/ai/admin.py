from django.contrib import admin
from .models import FAQ, AIConversation


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ['id', 'category', 'question_short', 'is_active', 'view_count', 'resolution_count', 'created_at']
    list_filter = ['category', 'is_active']
    search_fields = ['question', 'answer', 'keywords']
    ordering = ['-created_at']
    list_per_page = 20

    @admin.display(description='问题')
    def question_short(self, obj):
        return obj.question[:50] + '...' if len(obj.question) > 50 else obj.question


@admin.register(AIConversation)
class AIConversationAdmin(admin.ModelAdmin):
    list_display = ['id', 'session_id_short', 'user_message_short', 'ai_response_short',
                    'confidence_score', 'is_escalated', 'feedback', 'created_at']
    list_filter = ['is_escalated', 'feedback', 'created_at']
    search_fields = ['user_message', 'ai_response']
    ordering = ['-created_at']
    list_per_page = 20
    readonly_fields = ['session_id', 'user_message', 'ai_response', 'context',
                       'confidence_score', 'created_at', 'updated_at']

    @admin.display(description='会话ID')
    def session_id_short(self, obj):
        return obj.session_id[:12] if obj.session_id else ''

    @admin.display(description='用户消息')
    def user_message_short(self, obj):
        return obj.user_message[:50] + '...' if len(obj.user_message) > 50 else obj.user_message

    @admin.display(description='AI回复')
    def ai_response_short(self, obj):
        return obj.ai_response[:50] + '...' if len(obj.ai_response) > 50 else obj.ai_response
