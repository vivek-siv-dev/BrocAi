from django.contrib import admin
from .models import Interview, ChatSession, ChatMessage

admin.site.register(Interview)
admin.site.register(ChatSession)
admin.site.register(ChatMessage)
