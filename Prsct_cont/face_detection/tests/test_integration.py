import io
import os
from unittest import mock

from django.test import TestCase, RequestFactory, override_settings
from django.urls import reverse

from face_detection import views
from . import test_detector as _
from ..models import FaceCapture


@override_settings(MEDIA_ROOT=os.path.join(os.path.dirname(__file__), 'tmp_media'))
class IntegrationTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        # Ensure media dir exists
        os.makedirs(self._media_root(), exist_ok=True)

    def tearDown(self):
        # Clean up created files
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

    def _media_root(self):
        return os.path.join(os.path.dirname(__file__), 'tmp_media')

    def test_home_view_returns_200(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    def test_captures_api_returns_json(self):
        # Create a couple of FaceCapture objects
        FaceCapture.objects.create(image='face_captures/test1.jpg')
        FaceCapture.objects.create(image='face_captures/test2.jpg')

        response = self.client.get(reverse('captures_api'))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('captures', data)
        self.assertIsInstance(data['captures'], list)

    def test_status_api_returns_status(self):
        response = self.client.get(reverse('status_api'))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('message', data)

    def test_clear_captures_deletes_records_and_files(self):
        # create a fake image file
        img_path = os.path.join(self._media_root(), 'face_captures')
        os.makedirs(img_path, exist_ok=True)
        fpath = os.path.join(img_path, 'to_delete.jpg')
        with open(fpath, 'wb') as f:
            f.write(b'fakeimg')

        # create DB record pointing to that file
        FaceCapture.objects.create(image='face_captures/to_delete.jpg')

        response = self.client.post(reverse('clear_captures'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(FaceCapture.objects.count(), 0)
        # file should be deleted
        self.assertFalse(os.path.exists(fpath))

    def test_video_feed_uses_mocked_camera(self):
        # Prepare a fake camera with a get_frame method
        class FakeCamera:
            def get_frame(self):
                # return a small jpeg-like bytes blob
                return b'JPEGBYTES'

        with mock.patch('face_detection.views._get_camera', return_value=FakeCamera()):
            request = self.factory.get(reverse('video_feed'))
            response = views.video_feed(request)
            # Should return a StreamingHttpResponse (or similar) and not raise
            self.assertIsNotNone(response)
            self.assertEqual(response.status_code, 200)
