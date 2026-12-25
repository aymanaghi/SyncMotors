# SyncMotors Postman collection

Import [the collection](SyncMotors.postman_collection.json) and [the empty environment template](SyncMotors.postman_environment.json) into Postman.

1. Select the SyncMotors environment.
2. Get the live API configuration from [SyncMotors documentation](https://syncmotors.net/docs/) or [request access](https://syncmotors.net/).
3. Fill in the local values for `auth_header` and `auth_value` using the exact documented authentication header name and complete value (including any prefix). The collection uses Postman's API Key helper to send this as a header; only header-based authentication is supported.
4. Fill in the complete HTTPS URLs for the requests you want to test: `search_url`, `detail_url`, and/or `request_url`. Add documented parameters in the Params tab.
5. Turn off automatic redirects in request settings before sending credentials. Confirm the URL belongs to the API provider.
6. Send a request and check the response and Tests output.

This is a configurable developer-preview collection: no production endpoint or response schema was independently verified, and no live requests have been tested. Generic tests check HTTP success and JSON parsing. The template contains no real credentials. Keep secret values local and do not export or share populated environments.

[Python SDK](../python-sdk/) · [Get API access](https://syncmotors.net/?utm_source=github&utm_medium=postman&utm_campaign=developer_acquisition)
