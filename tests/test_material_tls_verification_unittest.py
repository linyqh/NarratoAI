import tempfile
import unittest
from unittest import mock

from app.services import material


def _fake_response(payload=None, content=b""):
    response = mock.Mock()
    response.json.return_value = payload or {}
    response.content = content
    return response


class MaterialTlsVerificationTests(unittest.TestCase):
    """Stock-media requests carry API keys and must keep TLS verification on."""

    def _assert_verification_not_disabled(self, mock_get):
        self.assertTrue(mock_get.called)
        for call in mock_get.call_args_list:
            self.assertNotEqual(False, call.kwargs.get("verify", True))

    def test_pexels_search_verifies_tls(self):
        with mock.patch.object(material, "get_api_key", return_value="key"), mock.patch.object(
            material.requests, "get", return_value=_fake_response({"videos": []})
        ) as mock_get:
            material.search_videos_pexels("cats", 5)
        self._assert_verification_not_disabled(mock_get)

    def test_pixabay_search_verifies_tls(self):
        with mock.patch.object(material, "get_api_key", return_value="key"), mock.patch.object(
            material.requests, "get", return_value=_fake_response({"hits": []})
        ) as mock_get:
            material.search_videos_pixabay("cats", 5)
        self._assert_verification_not_disabled(mock_get)

    def test_video_download_verifies_tls(self):
        with tempfile.TemporaryDirectory() as save_dir, mock.patch.object(
            material.requests, "get", return_value=_fake_response(content=b"")
        ) as mock_get:
            material.save_video("https://example.com/video.mp4", save_dir)
        self._assert_verification_not_disabled(mock_get)


if __name__ == "__main__":
    unittest.main()
