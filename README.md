[README.md](https://github.com/user-attachments/files/23174171/README.md)
# Detector_Rostrossssssss

Sistema de detección facial en tiempo real construido con Django y OpenCV. Cada vez que la cámara identifica exactamente un rostro se genera una captura, se guarda como imagen en `media/face_captures/` y se registra en una base de datos SQLite. El panel web permite ver el stream en vivo, consultar las capturas recientes y vaciar el historial cuando sea necesario.

## Características
- **Transmisión en vivo** de la cámara web con resaltado en tiempo real de los rostros detectados.
- **Capturas automáticas** con sello de fecha y hora cuando hay un único rostro visible.
- **Notificación inmediata** si se detectan múltiples rostros para evitar capturas no deseadas.
- **Galería dinámica** de las últimas capturas almacenadas, actualizada mediante peticiones AJAX.
- **Limpieza rápida** de la base de datos e imágenes mediante un botón en la interfaz o una petición POST.
- **Registro en Django Admin** para inspeccionar las capturas almacenadas.

## Requisitos
- Python 3.10 o superior (desarrollo probado en Python 3.13).
- Pip y entorno virtual recomendado.
- Dependencias principales: Django 5.x, OpenCV (`opencv-python`), Pillow.
- Cámara web accesible desde el equipo que ejecuta la aplicación.

## Puesta en marcha
```bash
# Crear entorno virtual (opcional pero recomendado)
python -m venv .venv
.venv\Scripts\activate   # En Windows PowerShell: .\.venv\Scripts\Activate.ps1

# Instalar dependencias
pip install -r requirements.txt  # o pip install django opencv-python pillow

# Migraciones iniciales
python manage.py migrate

# Ejecutar el servidor de desarrollo
python manage.py runserver
```

Accede a `http://127.0.0.1:8000/` para ver el stream y las capturas. El proyecto usa SQLite por defecto (`db.sqlite3` en la raíz) por lo que no se requiere configuración adicional de base de datos.

## Uso de la interfaz
1. Inicia el servidor y visita la ruta principal.
2. Verás el video en vivo y un banner de estado que informa sobre capturas, advertencias o limpiezas.
3. Cuando haya exactamente un rostro en cuadro, el sistema guardará automáticamente la captura y la mostrará en la galería inferior.
4. Si se detectan dos o más rostros, aparecerá una advertencia y no se guardarán imágenes.
5. El botón **“Vaciar capturas”** elimina todas las entradas de la base de datos y borra los archivos asociados del directorio `media/face_captures/`.

## Endpoints relevantes
- `GET /` – Página principal con stream y galería.
- `GET /video_feed/` – Stream MJPEG generado por OpenCV.
- `GET /api/captures/` – Últimas capturas en formato JSON.
- `GET /api/status/` – Estado actual del sistema (mensajes de éxito/advertencia).
- `POST /capturas/limpiar/` – Elimina todas las capturas guardadas.
- `GET /admin/` – Panel de administración de Django (requiere superusuario).

## Administración y mantenimiento
- Crear superusuario para acceder al panel:
	```bash
	python manage.py createsuperuser
	```
- Las capturas se guardan en `media/face_captures/`. Se recomienda revisar este directorio periódicamente si se ejecuta la aplicación de forma continua.
- Para modificar el número de capturas mostradas o la frecuencia de actualización, ajusta las constantes en `face_detection/views.py` y el script de la plantilla `home.html`.

## Próximos pasos sugeridos
- Añadir autenticación para limitar el acceso al panel de capturas.
- Persistir configuraciones (por ejemplo frecuencia de captura o umbrales) en la base de datos.
- Integrar almacenamiento externo (S3, Azure Blob, etc.) para entornos de producción.

---

Desarrollado por Carlosllivi. Si deseas contribuir, crea un fork del repositorio y envía un pull request con tus mejoras.
