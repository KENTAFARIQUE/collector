from django.contrib import admin
from .models import TelegramLink

@admin.register(TelegramLink)
class TelegramLinkAdmin(admin.ModelAdmin):
    list_display = ['telegram_id', 'user', 'is_active', 'linked_at', 'last_activity']
    list_filter = ['is_active', 'linked_at']
    search_fields = ['telegram_id', 'user__username']