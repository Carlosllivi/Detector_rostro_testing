import cv2

# Inicializar el sustractor de fondo MOG2
# Es uno de los mejores para crear el modelo del fondo
fgbg = cv2.createBackgroundSubtractorMOG2(history=500, varThreshold=16, detectShadows=True)

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: No se pudo abrir la cámara.")
    exit()

print("Presiona 'q' para salir.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Aplicar el sustractor de fondo
    fgmask = fgbg.apply(frame)

    # Limpiar el ruido y rellenar los huecos en la máscara de movimiento
    fgmask = cv2.medianBlur(fgmask, 5) 
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    fgmask = cv2.dilate(fgmask, kernel, iterations=2)

    # Encontrar contornos de los objetos en movimiento
    # La máscara de primer plano (fgmask) es una imagen binaria
    contours, _ = cv2.findContours(fgmask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Dibujar un recuadro alrededor de los objetos en movimiento
    for contour in contours:
        # Filtrar por área mínima para evitar el ruido pequeño
        if cv2.contourArea(contour) < 1000:  # Ajusta este valor según sea necesario
            continue
        
        # Obtener el rectángulo delimitador (x, y, ancho, alto)
        (x, y, w, h) = cv2.boundingRect(contour)
        
        # Dibujar un rectángulo verde (BGR: 0, 255, 0)
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(frame, 'Movimiento detectado', (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)


    # Mostrar el frame original con los recuadros y la máscara de movimiento
    cv2.imshow('Detector de Movimiento (MOG2)', frame)
    # cv2.imshow('Mascara de Movimiento', fgmask) # Puedes ver la máscara si quieres

    if cv2.waitKey(1) & 0xFF == ord('s'):
        break

cap.release()
cv2.destroyAllWindows()