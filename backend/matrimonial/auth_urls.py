from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_user, name='auth_register'),
    path('login/', views.login_user, name='auth_login'),
    path('guest/', views.guest_session, name='auth_guest'),
    path('me/', views.me_profile, name='auth_me'),
    path('me/avatar/', views.me_avatar, name='auth_me_avatar'),
    path('me/delete/', views.delete_my_account, name='auth_me_delete'),
    path('me/social-import/', views.import_social_bio, name='auth_me_social_import'),
]
