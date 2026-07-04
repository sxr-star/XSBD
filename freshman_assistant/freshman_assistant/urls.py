from django.contrib import admin
from django.urls import path, include
from django.shortcuts import render


def chat_test_page(request):
    return render(request, 'ai/chat_test.html')


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/ai/', include('ai.urls')),
    path('api/', include('api.urls')),
    path('chat-test/', chat_test_page, name='chat_test'),
    path('', chat_test_page, name='home'),
]
