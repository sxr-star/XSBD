import re
import requests
import logging
from django.conf import settings
from .models import FAQ, AIConversation

logger = logging.getLogger(__name__)


class RagService:
    """基于关键词的简单RAG检索"""

    STOPWORDS = {'的', '是', '在', '我', '有', '和', '就', '不', '人', '都', '一', '一个',
                 '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有',
                 '看', '好', '自己', '这', '那', '里', '什么', '怎么', '如何', '请问'}

    @staticmethod
    def tokenize(text):
        text = re.sub(r'[^\w\u4e00-\u9fff]', ' ', text)
        tokens = [t for t in text.split() if t and t not in RagService.STOPWORDS and len(t) > 1]
        return set(tokens)

    @staticmethod
    def search_faqs(query, top_k=5):
        query_tokens = RagService.tokenize(query)
        if not query_tokens:
            return []

        results = []
        for faq in FAQ.objects.filter(is_active=True):
            faq_tokens = RagService.tokenize(faq.question) | RagService.tokenize(faq.keywords or '')
            if not faq_tokens:
                continue
            overlap = query_tokens & faq_tokens
            if overlap:
                similarity = len(overlap) / max(len(query_tokens), 1)
                results.append({'faq': faq, 'similarity': similarity})

        results.sort(key=lambda x: x['similarity'], reverse=True)
        return results[:top_k]

    @staticmethod
    def build_context(query, top_faqs):
        if not top_faqs:
            return ""
        parts = [f"问题: {item['faq'].question}\n答案: {item['faq'].answer}" for item in top_faqs]
        return "\n\n".join(parts)


class LLMService:
    """大模型调用服务，支持豆包火山方舟"""

    @staticmethod
    def generate_response(query, context, history_context=None):
        provider = settings.AI_CONFIG.get('LLM_PROVIDER', 'doubao')
        if provider == 'doubao':
            return LLMService._call_doubao(query, context, history_context)
        return LLMService._call_dify(query, context, history_context)

    @staticmethod
    def _call_doubao(query, context, history_context):
        api_key = settings.AI_CONFIG.get('DOUBAO_API_KEY')
        api_url = settings.AI_CONFIG.get('DOUBAO_API_URL')
        model_id = settings.AI_CONFIG.get('DOUBAO_MODEL_ID')

        system_prompt = (
            '你是一位专业的大学生新生报到智能助手，名叫"小新"。'
            '优先使用【相关知识】中的信息回答用户问题。'
            '如果没有相关信息，基于常识简短回答，并提醒用户联系学校官方确认。'
            '回答简洁（100-200字）、友好，符合大学生交流习惯，使用中文。'
        )

        context_section = ""
        if context:
            context_section = f"\n\n【相关知识】\n{context}\n"
        if history_context and isinstance(history_context, list):
            context_section += "\n【历史对话】\n"
            for item in history_context[-5:]:
                context_section += f"用户: {item.get('user', '')}\n小新: {item.get('assistant', '')}\n"

        user_prompt = f"{context_section}\n【当前问题】\n{query}\n\n请回答:"

        payload = {
            'model': model_id,
            'messages': [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt}
            ],
            'temperature': 0.5,
            'max_tokens': 2000,
        }
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
        }

        resp = requests.post(api_url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()

        answer = ''
        if 'choices' in data and data['choices']:
            answer = data['choices'][0].get('message', {}).get('content', '').strip()
        if not answer:
            answer = data.get('message', '抱歉，我暂时无法回答这个问题。')
        return answer, 0.85

    @staticmethod
    def _call_dify(query, context, history_context):
        api_key = settings.AI_CONFIG.get('LLM_API_KEY')
        api_url = settings.AI_CONFIG.get('LLM_API_URL', 'https://api.dify.ai/v1/chat-messages')

        messages = []
        if history_context and isinstance(history_context, list):
            for item in history_context[-5:]:
                messages.append({'role': 'user', 'content': item.get('user', '')})
                messages.append({'role': 'assistant', 'content': item.get('assistant', '')})

        system_prompt = (
            '你是大学生新生报到智能助手。优先使用提供的上下文信息回答；'
            '若没有相关信息可基于常识回答，但要注明信息来源；'
            '回答简洁友好，使用中文。'
        )
        user_prompt = f"{system_prompt}\n\n相关知识:\n{context}\n\n用户问题: {query}\n\n请回答:"

        messages.append({'role': 'user', 'content': user_prompt})

        payload = {
            'inputs': {},
            'query': query,
            'response_mode': 'blocking',
            'user': 'student_user',
            'messages': messages,
        }
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
        }

        resp = requests.post(api_url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()

        answer = data.get('answer', '').strip() or data.get('message', '抱歉，我暂时无法回答这个问题。')
        confidence = 0.85 if data.get('success') else 0.7
        return answer, confidence


class ConversationService:
    @staticmethod
    def create_conversation(student_id, user_message, session_id=None):
        conversation = AIConversation(
            student_id=student_id,
            session_id=session_id,
            user_message=user_message,
        )
        conversation.save()
        return conversation

    @staticmethod
    def update_conversation(conversation, ai_response, source_faq=None, confidence_score=None, is_escalated=False, escalation_reason=""):
        conversation.ai_response = ai_response
        if source_faq:
            conversation.source_faq_id = source_faq
        if confidence_score is not None:
            conversation.confidence_score = confidence_score
        conversation.is_escalated = is_escalated
        conversation.escalation_reason = escalation_reason
        conversation.save()
        return conversation

    @staticmethod
    def get_session_history(session_id):
        return list(AIConversation.objects.filter(session_id=session_id).order_by('created_at'))

    @staticmethod
    def submit_feedback(conversation_id, feedback, comment=""):
        from django.db import models
        try:
            conversation = AIConversation.objects.get(id=conversation_id)
            conversation.feedback = feedback
            conversation.save()
            if feedback == 'helpful' and conversation.source_faq_id:
                FAQ.objects.filter(id=conversation.source_faq_id_id).update(
                    resolution_count=models.F('resolution_count') + 1
                )
            return True
        except AIConversation.DoesNotExist:
            return False

    @staticmethod
    def escalate_to_human(conversation_id, reason=""):
        try:
            conversation = AIConversation.objects.get(id=conversation_id)
            conversation.is_escalated = True
            conversation.escalation_reason = reason
            conversation.save()
            return True
        except AIConversation.DoesNotExist:
            return False


class AIChatService:
    @staticmethod
    def process_message(student_id, user_message, session_id=None):
        top_k = settings.AI_CONFIG.get('TOP_K_RESULTS', 5)
        confidence_threshold = settings.AI_CONFIG.get('CONFIDENCE_THRESHOLD', 0.7)
        low_confidence_threshold = settings.AI_CONFIG.get('LOW_CONFIDENCE_THRESHOLD', 0.4)

        conversation = ConversationService.create_conversation(student_id, user_message, session_id)

        top_faqs = RagService.search_faqs(user_message, top_k=top_k)
        context = RagService.build_context(user_message, top_faqs)

        history_context = []
        if session_id:
            history_list = ConversationService.get_session_history(session_id)
            if len(history_list) > 1:
                for h in history_list[:-1]:
                    history_context.append({
                        'user': h.user_message,
                        'assistant': h.ai_response
                    })

        ai_response, confidence = LLMService.generate_response(user_message, context, history_context)

        source_faq = top_faqs[0]['faq'] if top_faqs and top_faqs[0]['similarity'] > 0.5 else None
        if source_faq:
            source_faq.view_count += 1
            source_faq.save()

        is_escalated = confidence < low_confidence_threshold
        escalation_reason = "AI无法回答该问题" if is_escalated else ""

        ConversationService.update_conversation(
            conversation,
            ai_response=ai_response,
            source_faq=source_faq,
            confidence_score=confidence,
            is_escalated=is_escalated,
            escalation_reason=escalation_reason
        )

        suggestions = [item['faq'].question for item in top_faqs[:3]]

        return {
            'response': ai_response,
            'session_id': conversation.session_id,
            'source_faq_id': source_faq.id if source_faq else None,
            'confidence': confidence,
            'suggestions': suggestions,
            'escalation_available': confidence < confidence_threshold,
            'is_escalated': is_escalated,
        }


class StatisticsService:
    @staticmethod
    def get_ai_statistics():
        from django.db.models import Count
        total = AIConversation.objects.count()
        helpful = AIConversation.objects.filter(feedback='helpful').count()
        escalated = AIConversation.objects.filter(is_escalated=True).count()
        resolution_rate = round((helpful / total * 100) if total > 0 else 0, 2)

        top_faqs = FAQ.objects.order_by('-view_count')[:10].values('id', 'question', 'category', 'view_count', 'resolution_count')
        top_questions = AIConversation.objects.values('user_message').annotate(
            count=Count('id')
        ).order_by('-count')[:10]

        return {
            'total_conversations': total,
            'helpful_count': helpful,
            'unhelpful_count': AIConversation.objects.filter(feedback='unhelpful').count(),
            'escalated_count': escalated,
            'resolution_rate': resolution_rate,
            'top_faqs': list(top_faqs),
            'top_questions': list(top_questions),
        }
