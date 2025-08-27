from django.shortcuts import render

# Create your views here.
from django.shortcuts import render
import cv2
import pytesseract

def recognition_view(request):
    # Cargar imagen o frame
    img = cv2.imread("ejemplo.png")

    # Convertir a gris y reconocer texto
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    text = pytesseract.image_to_string(gray)

    return render(request, "recognition/recognition.html", {"text": text})

from django.http import HttpResponse

def index(request):
    return HttpResponse("Hola, este es el módulo Recognition funcionando 🚀")
