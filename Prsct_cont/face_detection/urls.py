from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('video_feed/', views.video_feed, name='video_feed'),
    path('api/captures/', views.captures_api, name='captures_api'),
    path('api/status/', views.status_api, name='status_api'),
    path('capturas/limpiar/', views.clear_captures, name='clear_captures'),
]