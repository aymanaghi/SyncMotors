# SyncMotors Python SDK

A lightweight, dependency-free JSON client for the SyncMotors automotive data API.

**Developer preview (0.1.0).** The client is contract-configurable, not a verified mapping of live API endpoints. Obtain your actual API URL, authentication header and paths from [SyncMotors](https://syncmotors.net/) or its [developer documentation](https://syncmotors.net/docs/). No endpoint path, filter name, response schema or authentication mechanism is assumed.

## Install from source

Python 3.10+.

```bash
git clone https://github.com/aymanaghi/SyncMotors.git
cd SyncMotors
python -m pip install ./python-sdk
```

This package has not been published to PyPI.

## Configuration

Set these environment variables in your shell or deployment's secret manager:

| Variable | Value |
| --- | --- |
| `SYNCMOTORS_BASE_URL` | HTTPS API base URL |
| `SYNCMOTORS_AUTH_HEADER` | Exact authentication header name from the docs |
| `SYNCMOTORS_AUTH_VALUE` | Complete header value, including any required prefix |
| `SYNCMOTORS_SEARCH_PATH` | Documented search path relative to the base URL |
| `SYNCMOTORS_DETAIL_PATH` | Documented detail path relative to the base URL, replacing the ID with `{id}` |

The search and detail paths are optional unless using the corresponding helper. Remove duplicate path prefixes if the base URL already includes them. Do not include query strings in paths.

## Quick start

```python
from syncmotors import SyncMotorsClient

client = SyncMotorsClient.from_env()
vehicles = client.search_vehicles()  # Pass only documented filter names as kwargs.
print(vehicles)
```

For any other documented JSON GET endpoint:

```python
import os
from syncmotors import SyncMotorsClient

client = SyncMotorsClient.from_env()
data = client.get(os.environ["SYNCMOTORS_REQUEST_PATH"])
print(data)
```

Use `client.get_vehicle(vehicle_id)` when the documented detail path uses an ID in the path. Responses are decoded JSON, with no assumed fields. For query filters, use `client.get(path, params={...})` with the documented keys.

## Errors and retries

- 401/403: `AuthenticationError`.
- 429: `RateLimitError` after limited retries (honours supported Retry-After values).
- Other non-success statuses: `APIError` with a `status` attribute.
- Connection failures and malformed JSON: `ResponseError`.
- Invalid configuration: `ConfigurationError`.

Transient GET requests retry at most twice by default. Redirects are rejected to protect authentication. HTTPS is required. Never expose API credentials in frontend code, logs or commits.

## Tests

```bash
python -m unittest discover -s python-sdk/tests -v
```

Tests use mocked HTTP responses; they do not call production or require an API key.

[Request API access](https://syncmotors.net/?utm_source=github&utm_medium=sdk&utm_campaign=developer_acquisition) · [Postman collection](../postman/)
