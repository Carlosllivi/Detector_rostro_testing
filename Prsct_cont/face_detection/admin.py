from django.contrib import admin

from .models import FaceCapture


@admin.register(FaceCapture)
class FaceCaptureAdmin(admin.ModelAdmin):
	list_display = ('id', 'timestamp', 'image')
	ordering = ('-timestamp',)
