from django.shortcuts import render
from django.http import StreamingHttpResponse, HttpResponse
import cv2
import numpy as np
import os
import pytesseract
from datetime import datetime

# Captura de cámara
cap = cv2.VideoCapture(0)

# Variables globales
last_x, last_y = -1, -1
canvas = None
color = (0, 0, 255)
thickness = 5

# Modos
mode = "draw"  # "draw", "shape", "ocr"

# Carpeta para guardar imágenes
SAVE_DIR = "drawing_saved"
if not os.path.exists(SAVE_DIR):
    os.makedirs(SAVE_DIR)

# Generador de frames
def generate_frames():
    global last_x, last_y, canvas, color, thickness, mode

    if canvas is None:
        ret, frame = cap.read()
        if not ret:
            return
        canvas = np.zeros_like(frame)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Convertir a HSV para detectar marcador azul
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        lower_blue = np.array([100, 150, 0])
        upper_blue = np.array([140, 255, 255])
        mask = cv2.inRange(hsv, lower_blue, upper_blue)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            c = max(contours, key=cv2.contourArea)
            x, y, w, h = cv2.boundingRect(c)
            cx, cy = x + w // 2, y + h // 2

            global last_x, last_y

            if last_x == -1:
                last_x, last_y = cx, cy

            # Módulos según modo
            if mode == "draw":
                cv2.line(canvas, (last_x, last_y), (cx, cy), color, thickness)
            elif mode == "shape":
                # Detectar figura aproximada
                cv2.line(canvas, (last_x, last_y), (cx, cy), color, thickness)
                approx_canvas = canvas.copy()
                gray = cv2.cvtColor(approx_canvas, cv2.COLOR_BGR2GRAY)
                _, thresh = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY)
                cnts, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                for cnt in cnts:
                    peri = cv2.arcLength(cnt, True)
                    approx = cv2.approxPolyDP(cnt, 0.04 * peri, True)
                    if len(approx) == 3:
                        cv2.drawContours(canvas, [approx], 0, (0,255,0), 2)
                    elif len(approx) == 4:
                        cv2.drawContours(canvas, [approx], 0, (255,0,0), 2)
                    elif len(approx) > 4:
                        cv2.drawContours(canvas, [approx], 0, (0,0,255), 2)
            elif mode == "ocr":
                cv2.line(canvas, (last_x, last_y), (cx, cy), color, thickness)

            last_x, last_y = cx, cy
        else:
            last_x, last_y = -1, -1

        frame = cv2.add(frame, canvas)
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

# Vista principal
def index(request):
    return render(request, 'drawing/index.html')

# Streaming
def video_feed(request):
    return StreamingHttpResponse(generate_frames(),
                                 content_type='multipart/x-mixed-replace; boundary=frame')

# Control de color
def set_color(request, r, g, b):
    global color
    color = (int(b), int(g), int(r))
    return render(request, 'drawing/index.html')

# Control de grosor
def set_thickness(request, t):
    global thickness
    thickness = int(t)
    return render(request, 'drawing/index.html')

# Limpiar canvas
def clear_canvas(request):
    global canvas
    canvas = None
    return render(request, 'drawing/index.html')

# Cambiar modo
def set_mode(request, m):
    global mode
    if m in ["draw","shape","ocr"]:
        mode = m
    return render(request, 'drawing/index.html')

# Guardar dibujo
def save_canvas(request):
    global canvas
    if canvas is not None:
        filename = os.path.join(SAVE_DIR, f"drawing_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        cv2.imwrite(filename, canvas)
        return HttpResponse(f"Dibujo guardado: {filename}")
    return HttpResponse("No hay dibujo para guardar.")

# Reconocimiento OCR
def get_text(request):
    global canvas
    if canvas is not None:
        gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
        text = pytesseract.image_to_string(gray)
        return HttpResponse(f"Texto detectado: {text}")
    return HttpResponse("No hay dibujo para OCR.")
