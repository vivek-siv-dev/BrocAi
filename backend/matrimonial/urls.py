from django.urls import path
from . import views

urlpatterns = [
    path('preview/', views.sample_preview_profiles, name='sample_preview_profiles'),
    path('site-content/', views.public_site_content, name='public_site_content'),
    path('matches/', views.matches_list, name='matches_list'),
    path('liked/', views.liked_profiles_list, name='liked_profiles_list'),
    path('shortlist/<int:target_id>/', views.toggle_shortlist, name='toggle_shortlist'),
    path('connections/', views.connections_view, name='connections_view'),
    path('connections/<int:connection_id>/message/', views.send_direct_message, name='send_direct_message'),
    path('prime/upgrade/', views.upgrade_prime, name='upgrade_prime'),
    path('admin/overview/', views.admin_overview, name='admin_overview'),
    path('admin/profiles/<int:profile_id>/', views.admin_manage_profile, name='admin_manage_profile'),
    path('admin/feedback/<int:feedback_id>/', views.admin_review_feedback, name='admin_review_feedback'),
    path('admin/site-content/', views.admin_update_site_content, name='admin_update_site_content'),
]
