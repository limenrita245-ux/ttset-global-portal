from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('api/chat/', views.chat_api, name='chat_api'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('rules/', views.rule_list, name='rule_list'),
    path('rules/add/', views.rule_create, name='rule_create'),
    path('rules/<int:pk>/edit/', views.rule_edit, name='rule_edit'),
    path('rules/<int:pk>/delete/', views.rule_delete, name='rule_delete'),
    path('chat-logs/', views.chat_logs, name='chat_logs'),
    path('bot-settings/', views.bot_settings, name='bot_settings'),
]
