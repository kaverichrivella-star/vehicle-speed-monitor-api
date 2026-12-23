import json
import unittest
from io import BytesIO
from unittest.mock import patch
from urllib.error import HTTPError

from src.waha_client import WahaApiError, WahaClient


class FakeResponse:
    def __init__(self, body: bytes, status: int = 200) -> None:
        self.body = body
        self.status = status

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self) -> bytes:
        return self.body


class WahaClientTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = WahaClient("http://localhost:3000/", "test-key")

    @patch("src.waha_client.urlopen")
    def test_get_sessions_routes_and_validates_json_list(self, mock_urlopen: object) -> None:
        mock_urlopen.return_value = FakeResponse(b'[{"name":"default","status":"WORKING"}]')

        sessions = self.client.get_sessions()

        self.assertEqual(sessions, [{"name": "default", "status": "WORKING"}])
        request = mock_urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "http://localhost:3000/api/sessions")
        self.assertEqual(request.get_method(), "GET")
        self.assertEqual(request.get_header("X-api-key"), "test-key")

    @patch("src.waha_client.urlopen")
    def test_send_text_posts_expected_json_and_accepts_object_response(
        self, mock_urlopen: object
    ) -> None:
        mock_urlopen.return_value = FakeResponse(
            b'{"id":"message-id","ack":1}', status=201
        )

        result = self.client.send_text("15551234567@c.us", "Hello", "default")

        self.assertEqual(result, {"id": "message-id", "ack": 1})
        request = mock_urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "http://localhost:3000/api/sendText")
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(
            json.loads(request.data),
            {"session": "default", "chatId": "15551234567@c.us", "text": "Hello"},
        )
        self.assertEqual(request.get_header("Content-type"), "application/json")
        self.assertEqual(mock_urlopen.call_args.kwargs["timeout"], 10.0)

    @patch("src.waha_client.urlopen")
    def test_start_session_posts_session_name(self, mock_urlopen: object) -> None:
        mock_urlopen.return_value = FakeResponse(b'{"name":"default","status":"STARTING"}')

        result = self.client.start_session()

        self.assertEqual(result["name"], "default")
        request = mock_urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "http://localhost:3000/api/sessions/start")
        self.assertEqual(json.loads(request.data), {"name": "default"})

    @patch("src.waha_client.urlopen")
    def test_http_error_is_reported_with_status(self, mock_urlopen: object) -> None:
        mock_urlopen.side_effect = HTTPError(
            "http://localhost:3000/api/sessions",
            401,
            "Unauthorized",
            {},
            BytesIO(b'{"message":"Unauthorized"}'),
        )

        with self.assertRaisesRegex(WahaApiError, "HTTP 401"):
            self.client.get_sessions()

    @patch("src.waha_client.urlopen")
    def test_sessions_rejects_unexpected_json_shape(self, mock_urlopen: object) -> None:
        mock_urlopen.return_value = FakeResponse(b'{"name":"default"}')

        with self.assertRaisesRegex(WahaApiError, "unexpected JSON shape"):
            self.client.get_sessions()

    @patch("src.waha_client.urlopen")
    def test_send_text_rejects_non_object_response(self, mock_urlopen: object) -> None:
        mock_urlopen.return_value = FakeResponse(b'["unexpected"]')

        with self.assertRaisesRegex(WahaApiError, "unexpected JSON shape"):
            self.client.send_text("15551234567@c.us", "Hello")

    @patch("src.waha_client.urlopen")
    def test_invalid_json_is_reported(self, mock_urlopen: object) -> None:
        mock_urlopen.return_value = FakeResponse(b"not-json")

        with self.assertRaisesRegex(WahaApiError, "invalid JSON"):
            self.client.get_sessions()

    def test_send_text_rejects_empty_fields_before_request(self) -> None:
        with self.assertRaisesRegex(ValueError, "chat_id"):
            self.client.send_text(" ", "Hello")
        with self.assertRaisesRegex(ValueError, "text"):
            self.client.send_text("15551234567@c.us", " ")


if __name__ == "__main__":
    unittest.main()
