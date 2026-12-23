# WhatsApp API Integration & Testing (WAHA)

A hands-on local integration project for running WAHA in Docker, connecting a WhatsApp session, and exercising its REST API from Python or Postman.

## What is included

- Docker Compose configuration for a locally exposed WAHA service with persistent session data.
- A small Python client for listing sessions and sending a text message.
- Unit tests for request routing, authentication headers, JSON payloads, response parsing, and error handling.
- A Postman collection for checking sessions, starting a session, and sending text.
- An incoming-message webhook design documented as a **planned extension**. No webhook receiver or automatic reply workflow is implemented.

The code and collection are integration examples; successful WhatsApp delivery requires a running WAHA instance, a connected WhatsApp session, and a valid recipient.

## Requirements

- Docker Desktop with Docker Compose
- Python 3.10 or newer
- Postman (optional)
- A WhatsApp account that you are authorized to connect and message

## Start WAHA

From this directory in PowerShell:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and replace the example API key with a long random value. Generate one with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Start the service:

```powershell
docker compose up -d
docker compose logs -f waha
```

Open `http://localhost:3000` and use the WAHA dashboard to start the `default` session. Scan its QR code with WhatsApp on your phone, then wait for the session to report `WORKING`. Keep the API key private; this project binds the service to localhost and does not commit `.env`.

Stop the service with `docker compose down`. The named Docker volume preserves WAHA session data between restarts. To remove the session data, remove that volume explicitly with `docker compose down --volumes`.

## Run the client

Set the same API key in the current PowerShell session (the value in `.env` is not automatically loaded by Python):

```powershell
$env:WAHA_API_KEY = "your-local-api-key"
$env:WAHA_BASE_URL = "http://127.0.0.1:3000"
```

List sessions and inspect the JSON response:

```powershell
python -m src.cli sessions
```

Send a real WhatsApp message only after confirming the session is connected and that you have permission to contact the recipient. WAHA chat IDs commonly use the international number followed by `@c.us`:

```powershell
python -m src.cli send --chat-id "15551234567@c.us" --text "Hello from the WAHA integration project"
```

The client uses `X-Api-Key`, sends the documented `session`, `chatId`, and `text` JSON fields, accepts successful 2xx responses, and requires JSON responses with the expected top-level shapes. A successful HTTP response indicates WAHA accepted the request; it is not independent proof that the recipient received or read the message.

## Run tests

The tests use Python's standard library and mock HTTP responses; they do not require Docker, a WhatsApp account, or network access.

```powershell
python -m unittest discover -s tests -v
```

## Use the Postman collection

Import `postman/WAHA-Integration.postman_collection.json` into Postman, then set the collection variables:

| Variable | Example |
| --- | --- |
| `baseUrl` | `http://127.0.0.1:3000` |
| `apiKey` | The local key from `.env` |
| `session` | `default` |
| `chatId` | `15551234567@c.us` |
| `text` | `Hello from Postman` |

The collection checks HTTP status codes and basic JSON response shapes for the sessions, start-session, and send-text requests. Starting or sending a message makes a request to the WAHA instance; send-text can deliver a real message.

## API and webhook scope

The requests target WAHA's `/api/sessions`, `/api/sessions/start`, and `/api/sendText` endpoints. The service's own API documentation is available from the local WAHA web interface.

**Planned extension only:** an incoming-message webhook receiver could accept WAHA events, validate and deduplicate them, apply an allowlisted reply policy, and call `/api/sendText` for an automated response. This repository does not configure a webhook URL or implement that receiver or reply workflow.
