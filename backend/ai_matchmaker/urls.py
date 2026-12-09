from django.urls import path
from . import views

urlpatterns = [
    path('start/', views.start_interview, name='start_interview'),
    path('language/', views.set_language, name='set_language'),
    path('reset/', views.reset_interview, name='reset_interview'),
]
