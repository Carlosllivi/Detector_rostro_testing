from django.shortcuts import render
from django.http import JsonResponse, StreamingHttpResponse
from django.views.decorators import gzip
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.conf import settings

import cv2
import os
import threading

from .models import FaceCapture

class CaptureStatus:
    def __init__(self):
        self.lock = threading.Lock()
        self.message = ''
        self.level = 'info'
        self.updated_at = timezone.now()

    def update(self, message: str, level: str = 'info') -> None:
        now = timezone.localtime()
        with self.lock:
            if (
                message == self.message
                and (now - self.updated_at).total_seconds() < 2
            ):
                return
            self.message = message
            self.level = level
            self.updated_at = now

    def as_dict(self) -> dict:
        with self.lock:
            return {
                'message': self.message,
                'level': self.level,
                'updated_at': self.updated_at.isoformat(),
            }


status_tracker = CaptureStatus()

_camera_instance = None
_camera_lock = threading.Lock()


class VideoCamera:
    def __init__(self):
        self.video = cv2.VideoCapture(0)
        if not self.video.isOpened():
            raise RuntimeError("Error: No se pudo abrir la cámara.")

        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)

        self.frame = None
        self.lock = threading.Lock()
        self.last_capture_at = None

        self._initialize_frame()

        update_thread = threading.Thread(target=self._update_frame, daemon=True)
        update_thread.start()

    def __del__(self):
        if self.video.isOpened():
            self.video.release()

    def _initialize_frame(self):
        ret, frame = self.video.read()
        if ret:
            with self.lock:
                self.frame = frame

    def _update_frame(self):
        while True:
            ret, frame = self.video.read()
            if not ret:
                continue
            with self.lock:
                self.frame = frame

    def get_frame(self):
        with self.lock:
            if self.frame is None:
                return b''
            frame = self.frame.copy()

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
        )

        face_count = len(faces)

        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
            cv2.putText(
                frame,
                'Cara',
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (255, 0, 0),
                2,
            )

        if face_count > 1:
            warning_text = 'Solo se captura cuando hay 1 rostro'
            cv2.putText(
                frame,
                warning_text,
                (10, frame.shape[0] - 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 0, 255),
                2,
            )
            status_tracker.update(
                'Solo se puede capturar cuando se detecta un rostro.',
                'warning',
            )
        elif face_count == 1:
            self._persist_capture(frame)

        success, jpeg = cv2.imencode('.jpg', frame)
        if not success:
            return b''
        return jpeg.tobytes()

    def _persist_capture(self, frame):
        now = timezone.localtime()
        # Evita saturar el disco guardando varias capturas en el mismo instante
        if self.last_capture_at and (now - self.last_capture_at).total_seconds() < 1:
            return

        self.last_capture_at = now

        filename = now.strftime('face_%Y%m%d_%H%M%S_%f.jpg')
        relative_path = os.path.join('face_captures', filename)
        absolute_path = os.path.join(settings.MEDIA_ROOT, relative_path)
        os.makedirs(os.path.dirname(absolute_path), exist_ok=True)

        cv2.imwrite(absolute_path, frame)

        FaceCapture.objects.create(image=relative_path.replace('\\', '/'))
        status_tracker.update(
            f"Captura registrada: {now.strftime('%d/%m/%Y %H:%M:%S')}",
            'success',
        )


def _get_camera():
    global _camera_instance
    with _camera_lock:
        if _camera_instance is None:
            _camera_instance = VideoCamera()
    return _camera_instance


def gen(camera):
    while True:
        frame = camera.get_frame()
        if not frame:
            continue
        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n'
        )


@gzip.gzip_page
def video_feed(request):
    try:
        camera = _get_camera()
        return StreamingHttpResponse(
            gen(camera),
            content_type="multipart/x-mixed-replace;boundary=frame"
        )
    except Exception as e:
        print(f"Error en video_feed: {str(e)}")
        return None


def home(request):
    captures = FaceCapture.objects.order_by('-timestamp')[:12]
    return render(request, 'face_detection/home.html', {'captures': captures})


def captures_api(request):
    captures = FaceCapture.objects.order_by('-timestamp')[:12]
    items = [
        {
            'id': capture.id,
            'image_url': capture.image.url,
            'timestamp': timezone.localtime(capture.timestamp).strftime('%d/%m/%Y %H:%M:%S'),
        }
        for capture in captures
    ]
    return JsonResponse({'captures': items})


@require_POST
def clear_captures(request):
    captures = list(FaceCapture.objects.all())
    for capture in captures:
        if capture.image:
            capture.image.delete(save=False)
    FaceCapture.objects.all().delete()

    status_tracker.update('Todas las capturas se han eliminado.', 'info')
    return JsonResponse({'message': 'Se eliminaron todas las capturas.'})


def status_api(request):
    return JsonResponse(status_tracker.as_dict())