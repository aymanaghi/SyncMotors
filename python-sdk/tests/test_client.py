import io
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

from syncmotors import (
    APIError, AuthenticationError, ConfigurationError, RateLimitError,
    ResponseError, SyncMotorsClient,
)


def response(body=b'{"items": []}'):
    result = MagicMock()
    result.__enter__.return_value.read.return_value = body
    return result


def error(status, headers=None):
    return HTTPError("https://example.test", status, "test", headers or {}, io.BytesIO(b""))


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.client = SyncMotorsClient(
            base_url="https://example.test/api", auth_header="X-Test-Key",
            auth_value="fake-key", search_path="catalog", detail_path="catalog/{id}",
        )
        self.client._opener = MagicMock()
        self.client._opener.open.return_value = response()

    def test_search_and_encoding(self):
        self.assertEqual(self.client.search_vehicles(make="A & B", colors=["red", "blue"], unused=None), {"items": []})
        request = self.client._opener.open.call_args.args[0]
        self.assertEqual(request.full_url, "https://example.test/api/catalog?make=A+%26+B&colors=red&colors=blue")
        self.assertEqual(request.get_header("X-test-key"), "fake-key")

    def test_vehicle_id_encoded(self):
        self.client.get_vehicle("a/b?#")
        self.assertEqual(self.client._opener.open.call_args.args[0].full_url, "https://example.test/api/catalog/a%2Fb%3F%23")

    def test_external_path_rejected(self):
        for path in ["https://other.test/x", "//other.test/x", "a?secret=1", "a#frag"]:
            with self.subTest(path=path), self.assertRaises(ConfigurationError):
                self.client.get(path)
        self.client._opener.open.assert_not_called()

    def test_no_insecure_base(self):
        with self.assertRaises(ConfigurationError):
            SyncMotorsClient(base_url="http://example.test", auth_header="X-Key", auth_value="x")

    def test_auth_failure_no_retry(self):
        self.client._opener.open.side_effect = error(401)
        with self.assertRaises(AuthenticationError):
            self.client.get("catalog")
        self.assertEqual(self.client._opener.open.call_count, 1)

    @patch("syncmotors.client.time.sleep")
    def test_retry_429(self, sleep):
        self.client._opener.open.side_effect = [error(429, {"Retry-After": "2"}), response()]
        self.assertEqual(self.client.get("catalog"), {"items": []})
        sleep.assert_called_once_with(2)

    @patch("syncmotors.client.time.sleep")
    def test_long_retry_after_does_not_retry_early(self, sleep):
        self.client._opener.open.side_effect = error(429, {"Retry-After": "60"})
        with self.assertRaises(RateLimitError):
            self.client.get("catalog")
        sleep.assert_not_called()

    @patch("syncmotors.client.time.sleep")
    def test_retry_exhausted(self, sleep):
        self.client._opener.open.side_effect = [error(503), error(503), error(503)]
        with self.assertRaises(APIError) as caught:
            self.client.get("catalog")
        self.assertEqual(caught.exception.status, 503)
        self.assertEqual(self.client._opener.open.call_count, 3)

    @patch("syncmotors.client.time.sleep")
    def test_network_failure(self, sleep):
        self.client._opener.open.side_effect = URLError("failure")
        with self.assertRaises(ResponseError):
            self.client.get("catalog")
        self.assertEqual(self.client._opener.open.call_count, 3)

    def test_invalid_json(self):
        self.client._opener.open.return_value = response(b"not-json")
        with self.assertRaises(ResponseError):
            self.client.get("catalog")

    def test_redirect_rejected(self):
        self.client._opener.open.side_effect = error(302)
        with self.assertRaises(APIError) as caught:
            self.client.get("catalog")
        self.assertEqual(caught.exception.status, 302)

    def test_missing_paths(self):
        self.client.search_path = None
        self.client.detail_path = None
        with self.assertRaises(ConfigurationError):
            self.client.search_vehicles()
        with self.assertRaises(ConfigurationError):
            self.client.get_vehicle(1)


if __name__ == "__main__":
    unittest.main()
