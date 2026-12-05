# Graftcode integration

This project keeps the existing FastAPI app and database intact. A small pure-Python service is exposed through Graftcode Gateway as an additional layer; no REST routes were removed.

## What was added

- `graftcode/udhaar-service/udhaar_service.py` — `UdhaarService`, exposed automatically by Graftcode.
- `graftcode/udhaar-service/pyproject.toml` — module metadata for Graftcode/GMA.
- `gg.exe` — downloaded Graftcode Gateway for Windows (generated binary; not source).
- No API keys were changed. Existing `backend/.env`, including `SARVAM_API_KEY`, is untouched.

## Service methods

- `health()` — returns `ok`.
- `parse_utterance(transcript, customer_names?, confidence?)` — safe Hindi/English udhaar parsing.
- `extract_amount(text)` — returns `{ amount, amounts }`.
- `detect_language(text)` — returns `hi` or `en`.
- `build_reminder(shop_name, customer_name, balance, tone?, language?)` — reminder text only; nothing is sent.
- `whatsapp_link(phone, message)` — `wa.me` link; the user still taps Send in WhatsApp.

## Run locally

Use the native Windows gateway:

```powershell
.\gg.exe --runtime python `
  --modules .\graftcode\udhaar-service `
  --port 18080 `
  --httpPort 18081 `
  --corsAllowedOrigins http://localhost:5173,http://127.0.0.1:5173
```

Open Graftcode Vision:

```text
http://localhost:18080/GV
```

From Vision, copy the generated package-manager command for a Graft and install it in any app. No Graftcode account or project key is needed for local use. For stable registry URLs, portal visibility, access control, and MCP, create a project at <https://portal.graftcode.com/> and pass `--projectKey YOUR_PROJECT_KEY`.

Docker is not required for this native Windows run. The project's normal FastAPI app still runs independently on its existing port.
