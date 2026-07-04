from rest_framework import serializers
from .models import FAQ, AIConversation


class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ['id', 'question', 'answer', 'category', 'keywords', 'view_count']
        read_only_fields = ['view_count']


class FAQCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ['question', 'answer', 'category', 'keywords', 'is_active']


class AIConversationSerializer(serializers.ModelSerializer):
    source_faq = serializers.SerializerMethodField()

    class Meta:
        model = AIConversation
        fields = [
            'id', 'session_id', 'user_message', 'ai_response',
            'source_faq', 'confidence_score', 'is_escalated',
            'escalation_reason', 'feedback', 'created_at'
        ]
        read_only_fields = [
            'id', 'session_id', 'ai_response', 'source_faq',
            'confidence_score', 'is_escalated', 'escalation_reason',
            'feedback', 'created_at'
        ]

    def get_source_faq(self, obj):
        if obj.source_faq_id:
            return {
                'id': obj.source_faq_id.id,
                'question': obj.source_faq_id.question
            }
        return None


class AIChatRequestSerializer(serializers.Serializer):
    message = serializers.CharField(required=True, max_length=2000)
    session_id = serializers.CharField(required=False, allow_blank=True, max_length=64, default='')


class FeedbackRequestSerializer(serializers.Serializer):
    conversation_id = serializers.IntegerField(required=True)
    feedback = serializers.ChoiceField(choices=[('helpful', '有帮助'), ('unhelpful', '无帮助')], required=True)
    comment = serializers.CharField(required=False, max_length=500)


class EscalateRequestSerializer(serializers.Serializer):
    conversation_id = serializers.IntegerField(required=True)
    reason = serializers.CharField(required=False, max_length=200)