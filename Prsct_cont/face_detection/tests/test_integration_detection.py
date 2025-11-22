import os
import numpy as np
from unittest import mock

from django.test import TestCase, override_settings

from face_detection.views import VideoCamera, status_tracker
from face_detection.models import FaceCapture


@override_settings(MEDIA_ROOT=os.path.join(os.path.dirname(__file__), 'tmp_media'))
class VideoCameraIntegrationTests(TestCase):
    def setUp(self):
        # ensure media dir
        os.makedirs(self._media_root(), exist_ok=True)

    def tearDown(self):
        # cleanup media dir and DB
        media = self._media_root()
        if os.path.isdir(media):
            for root, dirs, files in os.walk(media, topdown=False):
                for name in files:
                    try:
                        os.remove(os.path.join(root, name))
                    except Exception:
                        pass
                for name in dirs:
                    try:
                        os.rmdir(os.path.join(root, name))
                    except Exception:
                        pass
        FaceCapture.objects.all().delete()

    def _media_root(self):
        return os.path.join(os.path.dirname(__file__), 'tmp_media')

    def _make_frame(self, w=160, h=120, color=(0, 0, 0)):
        # create a simple BGR image
        arr = np.zeros((h, w, 3), dtype=np.uint8)
        arr[:, :] = color
        return arr

    def test_persist_capture_when_one_face(self):
        # Fake VideoCapture.read to return a valid frame
        class FakeCapture:
            def __init__(self):
                self.opened = True

            def isOpened(self):
                return True

            def read(self):
                return True, VideoCameraIntegrationTests._frame

            def release(self):
                pass

        # fake cascade that reports one face
        class FakeCascade:
            def detectMultiScale(self, gray, scaleFactor, minNeighbors, minSize):
                return [[10, 10, 50, 50]]

        # prepare a shared frame for the fake capture
        VideoCameraIntegrationTests._frame = self._make_frame()

        with mock.patch('cv2.VideoCapture', return_value=FakeCapture()), \
             mock.patch('cv2.CascadeClassifier', return_value=FakeCascade()), \
             mock.patch('threading.Thread') as fake_thread:
            # thread start should be no-op
            fake_thread.return_value.start = lambda: None

            vc = VideoCamera()
            # call get_frame which should trigger _persist_capture once
            frame_bytes = vc.get_frame()

        # assert DB record created and file exists
        self.assertEqual(FaceCapture.objects.count(), 1)
        rec = FaceCapture.objects.first()
        abs_path = os.path.join(self._media_root(), rec.image.name)
        self.assertTrue(os.path.exists(abs_path))

    def test_no_persist_when_multiple_faces(self):
        class FakeCapture:
            def __init__(self):
                self.opened = True

            def isOpened(self):
                return True

            def read(self):
                return True, VideoCameraIntegrationTests._frame

            def release(self):
                pass

        class FakeCascadeMany:
            def detectMultiScale(self, gray, scaleFactor, minNeighbors, minSize):
                return [[10, 10, 50, 50], [70, 20, 30, 30]]

        VideoCameraIntegrationTests._frame = self._make_frame()

        with mock.patch('cv2.VideoCapture', return_value=FakeCapture()), \
             mock.patch('cv2.CascadeClassifier', return_value=FakeCascadeMany()), \
             mock.patch('threading.Thread') as fake_thread:
            fake_thread.return_value.start = lambda: None
            vc = VideoCamera()
            vc.get_frame()

        self.assertEqual(FaceCapture.objects.count(), 0)
