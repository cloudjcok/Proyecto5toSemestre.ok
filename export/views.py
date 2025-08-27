from django.shortcuts import render

# Create your views here.
from django.shortcuts import render
from .models import Drawing

def gallery(request):
    drawings = Drawing.objects.all()
    return render(request, 'export/gallery.html', {'drawings': drawings})

from django.http import HttpResponse

def index(request):
    return HttpResponse("Hola, este es el módulo Export funcionando 🚀")
