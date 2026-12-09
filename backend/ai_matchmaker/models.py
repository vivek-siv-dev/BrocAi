from django.conf import settings
from django.db import models


class Interview(models.Model):
    user_id = models.CharField(max_length=100)
    age = models.PositiveIntegerField(null=True, blank=True)
    location = models.CharField(max_length=100, null=True, blank=True)
    interests = models.TextField(null=True, blank=True)
    education = models.CharField(max_length=150, null=True, blank=True)
    occupation = models.CharField(max_length=100, null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user_id


class ChatSession(models.Model):
    LANGUAGE_CHOICES = [
        ('en', 'English'),
        ('ml', 'Malayalam'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='brocai_chat',
    )
    session_token = models.CharField(max_length=64, unique=True, db_index=True)
    language = models.CharField(max_length=8, choices=LANGUAGE_CHOICES, default='en')
    current_step = models.CharField(max_length=40, default='name')
    extracted_data = models.JSONField(default=dict, blank=True)
    completion_percent = models.PositiveIntegerField(default=0)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        owner = self.user.username if self.user else self.session_token
        return f'ChatSession({owner}, step={self.current_step})'


class ChatMessage(models.Model):
    SENDER_CHOICES = [
        ('brocai', 'BrocAi'),
        ('user', 'User'),
    ]

    session = models.ForeignKey(
        ChatSession, on_delete=models.CASCADE, related_name='messages'
    )
    sender = models.CharField(max_length=16, choices=SENDER_CHOICES)
    content = models.TextField()
    step_id = models.CharField(max_length=40, blank=True, default='')
    quick_replies = models.JSONField(default=list, blank=True)
    input_mode = models.CharField(max_length=24, default='text')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at', 'id']

    def __str__(self):
        return f'{self.sender}: {self.content[:40]}'
