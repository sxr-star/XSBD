from django.http import JsonResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny


def home(request):
    return JsonResponse({
        'success': True,
        'message': '大学生新生报到智能助手',
        'version': '1.0.0',
        'modules': {
            'ai_chat': '/api/ai/chat/',
            'faqs': '/api/ai/faqs/',
            'conversations': '/api/ai/conversations/',
            'statistics': '/api/ai/statistics/',
            'admin': '/admin/',
            'chat_test_page': '/api/chat-test/',
        }
    })


class HealthCheckView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({'success': True, 'message': '服务正常'})
