import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .models import FAQ, AIConversation
from .serializers import (
    FAQSerializer, FAQCreateSerializer, AIConversationSerializer,
    AIChatRequestSerializer, FeedbackRequestSerializer, EscalateRequestSerializer
)
from .services import AIChatService, ConversationService, StatisticsService

logger = logging.getLogger(__name__)


@method_decorator(csrf_exempt, name='dispatch')
class AIChatView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({
            'success': True,
            'message': 'AI智能问答接口',
            'usage': {
                'method': 'POST',
                'content_type': 'application/json',
                'params': {'message': '用户消息（必填）', 'session_id': '会话ID（可选）'}
            }
        })

    def post(self, request):
        serializer = AIChatRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'success': False, 'message': '请求参数错误', 'errors': serializer.errors},
                            status=status.HTTP_400_BAD_REQUEST)

        student_id = request.user.id if request.user.is_authenticated else None
        session_id = serializer.validated_data.get('session_id', '').strip() or None

        try:
            result = AIChatService.process_message(
                student_id=student_id,
                user_message=serializer.validated_data['message'],
                session_id=session_id
            )
        except Exception as e:
            logger.exception('AI聊天处理失败')
            return Response({'success': False, 'message': f'服务器处理失败: {e}'},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({'success': True, 'data': result})


class FAQListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        queryset = FAQ.objects.filter(is_active=True)
        if category := request.query_params.get('category'):
            queryset = queryset.filter(category=category)
        if keyword := request.query_params.get('keyword'):
            queryset = queryset.filter(
                Q(question__icontains=keyword) |
                Q(answer__icontains=keyword) |
                Q(keywords__icontains=keyword)
            )

        paginator = PageNumberPagination()
        paginator.page_size = int(request.query_params.get('page_size', 10))
        paginated = paginator.paginate_queryset(queryset, request)
        serializer = FAQSerializer(paginated, many=True)
        return paginator.get_paginated_response({'success': True, 'data': serializer.data})

    def post(self, request):
        if not request.user.is_staff:
            return Response({'success': False, 'message': '权限不足'}, status=status.HTTP_403_FORBIDDEN)

        serializer = FAQCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'success': False, 'message': '请求参数错误', 'errors': serializer.errors},
                            status=status.HTTP_400_BAD_REQUEST)

        faq = serializer.save()
        return Response({'success': True, 'data': FAQSerializer(faq).data},
                        status=status.HTTP_201_CREATED)


class FAQDetailView(APIView):
    permission_classes = [IsAdminUser]

    def get_object(self, pk):
        return FAQ.objects.get(pk=pk)

    def get(self, request, pk):
        try:
            return Response({'success': True, 'data': FAQSerializer(self.get_object(pk)).data})
        except FAQ.DoesNotExist:
            return Response({'success': False, 'message': 'FAQ不存在'}, status=status.HTTP_404_NOT_FOUND)

    def put(self, request, pk):
        try:
            faq = self.get_object(pk)
            serializer = FAQCreateSerializer(faq, data=request.data)
            if not serializer.is_valid():
                return Response({'success': False, 'message': '请求参数错误', 'errors': serializer.errors},
                                status=status.HTTP_400_BAD_REQUEST)
            faq = serializer.save()
            return Response({'success': True, 'data': FAQSerializer(faq).data})
        except FAQ.DoesNotExist:
            return Response({'success': False, 'message': 'FAQ不存在'}, status=status.HTTP_404_NOT_FOUND)

    def delete(self, request, pk):
        try:
            self.get_object(pk).delete()
            return Response({'success': True, 'message': '删除成功'})
        except FAQ.DoesNotExist:
            return Response({'success': False, 'message': 'FAQ不存在'}, status=status.HTTP_404_NOT_FOUND)


class ConversationHistoryView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        session_id = request.query_params.get('session_id')
        if session_id:
            conversations = ConversationService.get_session_history(session_id)
        else:
            conversations = list(AIConversation.objects.all().order_by('-created_at')[:50])

        paginator = PageNumberPagination()
        paginator.page_size = int(request.query_params.get('page_size', 20))
        paginated = paginator.paginate_queryset(conversations, request)
        serializer = AIConversationSerializer(paginated, many=True)
        return paginator.get_paginated_response({'success': True, 'data': serializer.data})


class FeedbackView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = FeedbackRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'success': False, 'message': '请求参数错误', 'errors': serializer.errors},
                            status=status.HTTP_400_BAD_REQUEST)

        success = ConversationService.submit_feedback(
            conversation_id=serializer.validated_data['conversation_id'],
            feedback=serializer.validated_data['feedback'],
            comment=serializer.validated_data.get('comment', '')
        )
        if success:
            return Response({'success': True, 'message': '反馈已提交'})
        return Response({'success': False, 'message': '对话记录不存在'}, status=status.HTTP_404_NOT_FOUND)


class EscalateView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = EscalateRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'success': False, 'message': '请求参数错误', 'errors': serializer.errors},
                            status=status.HTTP_400_BAD_REQUEST)

        success = ConversationService.escalate_to_human(
            conversation_id=serializer.validated_data['conversation_id'],
            reason=serializer.validated_data.get('reason', '')
        )
        if success:
            return Response({'success': True, 'message': '已标记转人工'})
        return Response({'success': False, 'message': '对话记录不存在'}, status=status.HTTP_404_NOT_FOUND)


class AIStatisticsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({'success': True, 'data': StatisticsService.get_ai_statistics()})
