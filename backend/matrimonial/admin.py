from django.contrib import admin
from .models import (
    UserProfile,
    Shortlist,
    ConnectionRequest,
    DirectMessage,
    AccountDeletionFeedback,
    SiteContent,
)

admin.site.register(UserProfile)
admin.site.register(Shortlist)
admin.site.register(ConnectionRequest)
admin.site.register(DirectMessage)
admin.site.register(AccountDeletionFeedback)
admin.site.register(SiteContent)
