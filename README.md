<div align="center">

<a href="https://syncmotors.net/?utm_source=github&utm_medium=readme&utm_campaign=developer_acquisition">
  <img src="assets/03-api.webp" alt="SyncMotors — Korean vehicle data and Encar API for developers" width="100%" />
</a>

# SyncMotors — Automotive Vehicle Data API

**Global inventory. Always in sync.**

Korean used-car data, vehicle search and inventory integrations for developers, dealerships and importers.

[**Get API access**](https://syncmotors.net/?utm_source=github&utm_medium=readme&utm_campaign=developer_acquisition) · [API documentation](https://syncmotors.net/docs/) · [Encar API](https://syncmotors.net/encar-api/)

</div>

---

## Build with Korean vehicle data

SyncMotors is an independent automotive data platform for teams building car marketplaces, dealer websites, import portals and inventory management software.

Connect your application to Korean used-car inventory through the SyncMotors Encar API, with structured vehicle information and inventory updates. Spend more time on your product and less time building data integrations.

| Vehicle data | Inventory intelligence | Dealer solutions |
| --- | --- | --- |
| Vehicle listings and specifications | Availability and price changes | Branded storefronts |
| Photos and configurable search filters | Inspection and insurance history | Telegram, WhatsApp and email alerts |

## Developer quick start

1. **[Request API access](https://syncmotors.net/?utm_source=github&utm_medium=readme&utm_campaign=developer_acquisition)** — ask about the trial and the plan that fits your project.
2. **[Read the developer documentation](https://syncmotors.net/docs/)** — confirm your base URL, authentication, endpoints and response fields.
3. **Make your first request** — choose a documented vehicle search or vehicle detail endpoint.
4. **Integrate** — connect your application to the API and handle pagination, rate limits, retries and inventory updates according to the documentation.

### Developer tools

| Tool | Get started |
| --- | --- |
| [Python SDK](python-sdk/) | Install a lightweight, configurable JSON client from this repository. |
| [Postman collection](postman/) | Import the collection and empty environment to test documented API requests. |

Both tools are developer previews. Configure the exact URLs and authentication header from your API documentation; live endpoint mappings have not yet been verified.

```bash
git clone https://github.com/aymanaghi/SyncMotors.git
cd SyncMotors
python -m pip install ./python-sdk
```

### Make a request with cURL

Use a complete request URL and the authentication header specified in your SyncMotors documentation. These are configuration placeholders, not a published endpoint or authentication scheme.

```bash
curl --fail-with-body --silent --show-error \
  --header "$SYNCMOTORS_AUTH_HEADER" \
  "$SYNCMOTORS_REQUEST_URL"
```

<sup>Keep API credentials on your server or in environment variables. Never commit your API key or expose it in browser-side code.</sup>

The API can be integrated from Python, JavaScript / TypeScript, PHP, Rust or other HTTP-capable environments. The live documentation is the source of truth for supported endpoints and fields.

## What you can build

| Use case | Integration |
| --- | --- |
| Car marketplace | Vehicle search, filters and listing detail pages |
| Dealership website | A searchable, branded inventory catalogue |
| Vehicle import platform | Korean vehicle sourcing, specifications and history |
| Inventory monitoring | Track listing availability and price changes |
| Customer notifications | Matching vehicle alerts via supported channels |

## Market coverage

| Market | Availability |
| --- | --- |
| South Korea (Encar) | Live |
| Japan | Planned |
| United States | Planned |
| Europe | Planned |

## FAQ

**Is SyncMotors an official Encar API?**  
No. SyncMotors is independent and is not affiliated with Encar.

**Can I integrate SyncMotors into my existing website or CRM?**  
Yes. Contact us to discuss your stack, required vehicle data and integration requirements.

**Can I try the API before subscribing?**  
Visit our website to check current trial availability, pricing and access requirements.

**Is this repository the API source code?**  
No. This repository contains our public developer landing page and integration tools. API access is provided separately; no commercial backend or private credentials are distributed here.

## Let's build your next automotive project

Tell us what you are building, your target market, expected inventory volume and the features you need.

**[Request API access or discuss your integration](https://syncmotors.net/?utm_source=github&utm_medium=readme&utm_campaign=developer_acquisition)**

[Website](https://syncmotors.net/) · [Developer documentation](https://syncmotors.net/docs/)

---

<div align="center">

<sub>SyncMotors · Global inventory. Always in sync.</sub>

</div>
