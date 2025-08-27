from django.urls import path
from . import views

urlpatterns = [
    # Ejemplo: ruta de prueba
    path('', views.index, name='export_index'),
]
