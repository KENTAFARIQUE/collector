from django.db import models
from django.conf import settings

class TelegramLink(models.Model):
    telegram_id = models.BigIntegerField(unique=True, verbose_name='Telegram ID')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='telegram_links'
    )
    chat_id = models.BigIntegerField(null=True, blank=True, verbose_name='Chat ID')
    is_active = models.BooleanField(default=True)
    linked_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Telegram связь'
        verbose_name_plural = 'Telegram связи'

    def __str__(self):
        return f"{self.user.username} -> {self.telegram_id}"