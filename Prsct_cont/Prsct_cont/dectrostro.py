import cv2

# Cargar el clasificador pre-entrenado para la detección de caras
# Asegúrate de que el archivo XML esté en tu directorio.
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# Inicializar la captura de video (0 para la cámara web principal)
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: No se pudo abrir la cámara.")
    exit()

print("Presiona 'q' para salir.")

while True:
    # 1. Leer un frame de la cámara
    ret, frame = cap.read()
    
    if not ret:
        break

    # 2. Convertir el frame a escala de grises (necesario para Haar Cascades)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # 3. Detectar caras
    # detectMultiScale es el corazón del algoritmo
    faces = face_cascade.detectMultiScale(
        gray, 
        scaleFactor=1.1,  # Cuánto se reduce la imagen en cada escala de imagen
        minNeighbors=5,   # Cuántos vecinos debe tener el rectángulo candidato
        minSize=(30, 30)  # Tamaño mínimo posible del objeto
    )

    # 4. Dibujar los recuadros delimitadores
    for (x, y, w, h) in faces:
        # Dibujar un rectángulo azul (BGR: 255, 0, 0)
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2) 
        cv2.putText(frame, 'Cara', (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 0, 0), 2)

    # 5. Mostrar el resultado
    cv2.imshow('Detector de Objetos (Caras)', frame)

    # 6. Salir al presionar 'q'
    if cv2.waitKey(1) & 0xFF == ord('s'):
        break

# Liberar los recursos
cap.release()
cv2.destroyAllWindows()