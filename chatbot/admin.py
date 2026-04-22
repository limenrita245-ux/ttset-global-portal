from django.contrib import admin
from .models import BotSetting, ChatLog, ChatRule


@admin.register(ChatRule)
class ChatRuleAdmin(admin.ModelAdmin):
    list_display = ('keyword', 'category', 'is_active', 'updated_at')
    list_filter = ('is_active', 'category')
    search_fields = ('keyword', 'response')


@admin.register(ChatLog)
class ChatLogAdmin(admin.ModelAdmin):
    list_display = ('user_message', 'matched_keyword', 'created_at')
    search_fields = ('user_message', 'bot_response', 'matched_keyword')
    readonly_fields = ('user_message', 'bot_response', 'matched_keyword', 'created_at')


@admin.register(BotSetting)
class BotSettingAdmin(admin.ModelAdmin):
    list_display = ('name', 'updated_at')
    search_fields = ('name', 'value')
