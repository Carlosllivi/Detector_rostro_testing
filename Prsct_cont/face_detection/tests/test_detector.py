import pytest
import types
import cv2

from face_detection import detector


def test_detect_faces_calls_detectMultiScale(monkeypatch):
    # Create a fake cascade object
    called = {}

    class FakeCascade:
        def detectMultiScale(self, img, scaleFactor, minNeighbors, minSize):
            called['args'] = (img.shape, scaleFactor, minNeighbors, minSize)
            return [[10, 20, 30, 40]]

    class GrayImage:
        def __init__(self):
            self.shape = (100, 100)

    gray = GrayImage()
    cascade = FakeCascade()

    faces = detector.detect_faces(gray, cascade, scaleFactor=1.2, minNeighbors=4, minSize=(10, 10))

    assert faces == [(10, 20, 30, 40)]
    assert called['args'][0] == gray.shape
    assert pytest.approx(called['args'][1]) == 1.2
    assert called['args'][2] == 4
    assert called['args'][3] == (10, 10)


def test_detect_faces_requires_cascade():
    class Img:
        shape = (10, 10)

    img = Img()
    with pytest.raises(ValueError):
        detector.detect_faces(img, None)


def test_draw_boxes_calls_cv2_functions(monkeypatch):
    # Monkeypatch cv2.rectangle and cv2.putText to capture calls
    rect_calls = []
    text_calls = []

    def fake_rectangle(img, p1, p2, color, thickness):
        rect_calls.append((p1, p2, color, thickness))

    def fake_putText(img, text, org, font, fontScale, color, thickness):
        text_calls.append((text, org, fontScale, color, thickness))

    monkeypatch.setattr(cv2, 'rectangle', fake_rectangle)
    monkeypatch.setattr(cv2, 'putText', fake_putText)

    class Img:
        pass

    img = Img()
    faces = [(5, 6, 10, 12), (20, 15, 8, 8)]

    out = detector.draw_boxes(img, faces, label='Test')

    assert out is img
    assert len(rect_calls) == 2
    assert rect_calls[0][0] == (5, 6)
    assert rect_calls[0][1] == (15, 18)
    assert len(text_calls) == 2
    assert text_calls[0][0] == 'Test'


def test_load_cascade_returns_classifier():
    clf = detector.load_cascade()
    assert isinstance(clf, cv2.CascadeClassifier)
