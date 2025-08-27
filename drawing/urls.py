from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='drawing_home'),
    path('video_feed/', views.video_feed, name='video_feed'),
    path('set_color/<int:r>/<int:g>/<int:b>/', views.set_color, name='set_color'),
    path('set_thickness/<int:t>/', views.set_thickness, name='set_thickness'),
    path('clear/', views.clear_canvas, name='clear_canvas'),
    path('mode/<str:m>/', views.set_mode, name='set_mode'),
    path('save/', views.save_canvas, name='save_canvas'),
    path('ocr/', views.get_text, name='get_text'),
]
