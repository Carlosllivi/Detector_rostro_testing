import cv2
from typing import List, Tuple, Optional


def load_cascade(path: Optional[str] = None) -> cv2.CascadeClassifier:
    if path is None:
        path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    return cv2.CascadeClassifier(path)


def detect_faces(
    gray_image,
    cascade: cv2.CascadeClassifier,
    scaleFactor: float = 1.1,
    minNeighbors: int = 5,
    minSize: Tuple[int, int] = (30, 30),
) -> List[Tuple[int, int, int, int]]:
    # Wrapper around the OpenCV detectMultiScale to make it testable
    if cascade is None:
        raise ValueError('cascade is required')
    faces = cascade.detectMultiScale(
        gray_image,
        scaleFactor=scaleFactor,
        minNeighbors=minNeighbors,
        minSize=minSize,
    )
    # Ensure we return a list of tuples
    return [tuple(f) for f in faces] if faces is not None else []


def draw_boxes(image, faces, label: str = 'Cara'):
    # Draw rectangles and labels on the image (in-place)
    for (x, y, w, h) in faces:
        cv2.rectangle(image, (x, y), (x + w, y + h), (255, 0, 0), 2)
        cv2.putText(image, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 0, 0), 2)
    return image
