"""Dependency-free read-only JSON client with explicit API contract configuration."""
from __future__ import annotations

import json
import os
import re
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class SyncMotorsError(Exception):
    """Base client error."""


class ConfigurationError(SyncMotorsError, ValueError):
    """Missing or invalid client configuration."""


class ResponseError(SyncMotorsError):
    """A network failure or invalid JSON response."""


class APIError(SyncMotorsError):
    """An unsuccessful HTTP response."""
    def __init__(self, status: int):
        self.status = status
        super().__init__(f"SyncMotors API returned HTTP {status}")


class AuthenticationError(APIError):
    """Authentication or authorization failed."""


class RateLimitError(APIError):
    """The API rate limit has been reached."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never forward a credential to an unexpected redirect target.
        return None


class SyncMotorsClient:
    """JSON GET client. Supply base URL, header and endpoint paths from your docs."""

    def __init__(
        self, *, base_url: str, auth_header: str, auth_value: str,
        search_path: str | None = None, detail_path: str | None = None,
        timeout: float = 20, max_retries: int = 2,
    ) -> None:
        try:
            url = urlsplit(base_url)
            if (url.scheme != "https" or not url.hostname or url.username
                    or url.password or url.query or url.fragment):
                raise ValueError
            _ = url.port
        except ValueError:
            raise ConfigurationError("base_url must be an HTTPS API base URL without credentials, query or fragment") from None
        if not re.fullmatch(r"[A-Za-z0-9!#$%&'*+.^_`|~-]+", auth_header or ""):
            raise ConfigurationError("auth_header must be a valid HTTP header name")
        if auth_header.lower() in {"host", "content-length", "connection", "transfer-encoding", "accept"}:
            raise ConfigurationError("auth_header is a reserved request header")
        if not auth_value or any(ord(char) < 32 or ord(char) == 127 for char in auth_value):
            raise ConfigurationError("auth_value must be a non-empty, single-line header value")
        if not 0 < timeout <= 120 or not isinstance(max_retries, int) or not 0 <= max_retries <= 5:
            raise ConfigurationError("timeout must be 0–120 seconds and max_retries must be 0–5")
        self.base_url = base_url.rstrip("/")
        self._headers = {"Accept": "application/json", auth_header: auth_value}
        self.search_path = search_path
        self.detail_path = detail_path
        self.timeout = timeout
        self.max_retries = max_retries
        self._opener = build_opener(_NoRedirect())

    @classmethod
    def from_env(cls, **kwargs: Any) -> SyncMotorsClient:
        """Read configuration from SYNCMOTORS_* environment variables."""
        config = {
            "base_url": os.getenv("SYNCMOTORS_BASE_URL", ""),
            "auth_header": os.getenv("SYNCMOTORS_AUTH_HEADER", ""),
            "auth_value": os.getenv("SYNCMOTORS_AUTH_VALUE", ""),
            "search_path": os.getenv("SYNCMOTORS_SEARCH_PATH"),
            "detail_path": os.getenv("SYNCMOTORS_DETAIL_PATH"),
        }
        config.update(kwargs)
        return cls(**config)

    def _url(self, path: str, params: Mapping[str, Any] | None) -> str:
        parsed = urlsplit(path)
        if (not path or parsed.scheme or parsed.netloc or path.startswith("//")
                or parsed.query or parsed.fragment or "\\" in path
                or any(ord(char) < 33 for char in path)):
            raise ConfigurationError("Use a relative documented path; pass query values through params")
        url = f"{self.base_url}/{path.lstrip('/')}"
        if params:
            values = {key: value for key, value in params.items() if value is not None}
            if values:
                url += "?" + urlencode(values, doseq=True)
        return url

    @staticmethod
    def _delay(attempt: int, retry_after: str | None) -> float | None:
        if retry_after:
            try:
                seconds = float(retry_after)
            except ValueError:
                try:
                    seconds = (parsedate_to_datetime(retry_after) - datetime.now(timezone.utc)).total_seconds()
                except (ValueError, TypeError, OverflowError):
                    seconds = 0.5 * (2 ** attempt)
            # Do not retry sooner than instructed by the server.
            return max(0, seconds) if 0 <= seconds <= 30 else None
        return min(0.5 * (2 ** attempt), 30)

    def get(self, path: str, *, params: Mapping[str, Any] | None = None) -> Any:
        """GET a documented relative path; return decoded JSON without assuming a schema."""
        url = self._url(path, params)
        for attempt in range(self.max_retries + 1):
            request = Request(url, headers=self._headers, method="GET")
            try:
                with self._opener.open(request, timeout=self.timeout) as response:
                    try:
                        return json.loads(response.read())
                    except (ValueError, UnicodeError):
                        raise ResponseError("API response is not valid JSON") from None
            except HTTPError as exc:
                status = exc.code
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                exc.close()
                if status in {401, 403}:
                    raise AuthenticationError(status) from None
                if status in {429, 502, 503, 504} and attempt < self.max_retries:
                    delay = self._delay(attempt, retry_after)
                    if delay is not None:
                        time.sleep(delay)
                        continue
                error = RateLimitError if status == 429 else APIError
                raise error(status) from None
            except (URLError, TimeoutError, OSError):
                # Avoid including request URLs or response bodies in errors.
                if attempt < self.max_retries:
                    time.sleep(0.5 * (2 ** attempt))
                    continue
                raise ResponseError("API connection failed or timed out") from None
        raise AssertionError("unreachable")

    def search_vehicles(self, **filters: Any) -> Any:
        """Use your configured vehicle search path and documented filter names."""
        if not self.search_path:
            raise ConfigurationError("Configure SYNCMOTORS_SEARCH_PATH from the API docs")
        return self.get(self.search_path, params=filters)

    def get_vehicle(self, vehicle_id: str | int) -> Any:
        """Use your configured detail path template with a single {id} placeholder."""
        if not self.detail_path or self.detail_path.count("{id}") != 1:
            raise ConfigurationError("Configure SYNCMOTORS_DETAIL_PATH with exactly one {id} placeholder")
        if isinstance(vehicle_id, bool) or not isinstance(vehicle_id, (str, int)) or not str(vehicle_id):
            raise ConfigurationError("vehicle_id must be a non-empty string or integer")
        return self.get(self.detail_path.replace("{id}", quote(str(vehicle_id), safe="")))
