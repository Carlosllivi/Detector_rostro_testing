from django.db import models

class FaceCapture(models.Model):
    timestamp = models.DateTimeField(auto_now_add=True)
    image = models.ImageField(upload_to='face_captures/')
    
    def __str__(self):
        return f"Captura de rostro - {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"
