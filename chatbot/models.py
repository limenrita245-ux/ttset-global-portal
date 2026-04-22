from django.db import models


class ChatRule(models.Model):
    keyword = models.CharField(max_length=100, unique=True)
    response = models.TextField()
    category = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['keyword']

    def __str__(self):
        return self.keyword


class BotSetting(models.Model):
    name = models.CharField(max_length=100, unique=True)
    value = models.TextField()
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    @classmethod
    def get_value(cls, name, default=''):
        obj, _ = cls.objects.get_or_create(name=name, defaults={'value': default})
        return obj.value


class ChatLog(models.Model):
    user_message = models.TextField()
    bot_response = models.TextField()
    matched_keyword = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user_message[:40]}'
