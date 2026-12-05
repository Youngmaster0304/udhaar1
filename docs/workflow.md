# Udhaar workflows

**Diagram sources:** [`diagrams/`](diagrams/)

## 1. Voice entry workflow

**Source:** [`diagrams/workflow-voice-entry.mmd`](diagrams/workflow-voice-entry.mmd)

```mermaid
flowchart TD
  Start[Open PWA / Home] --> Speak[Speak Hindi / English / Hinglish]
  Speak --> STT[Browser STT or STT adapter]
  STT --> Parse[POST /parse]
  Parse --> Check{confidence >= 0.70 AND customer + amount resolved?}

  Check -- no --> Clarify[Ask repeat / choose / confirm / new customer / keypad]
  Clarify --> Speak
  Check -- yes --> Confirm[Show reply + 3-second confirmation + Undo]
  Confirm --> Save[POST /entries]
  Save --> DB[(Save active credit/payment)]
  DB --> Readback[Sarvam TTS / browser speech fallback]
  Readback --> Done[Show saved + Undo]
```

### What is saved
- Customer, shop, amount, kind (`credit` / `payment`), source, transcript, confidence, timestamp.
- No audio is stored.
- Unknown names propose a new customer; nothing is saved until confirmed.
- Low confidence, missing amount, missing customer, or ambiguous alternatives ask for clarification.

## 2. Correction and undo workflow

```mermaid
flowchart TD
  Saved[Saved entry] --> Choice{Shopkeeper action}
  Choice -- Undo --> Undo[POST /entries/{id}/undo]
  Undo --> Restore[status=undone + undone_at; balance restored]
  Choice -- Repeat --> Parse[POST /parse again]
  Choice -- Keypad --> Keypad[Manual keypad + customer picker]
  Keypad --> Save[POST /entries source=keypad]
```

## 3. Daily summary workflow

```mermaid
flowchart LR
  Open[Open Home / Yaad] --> Summary[GET /summary/today]
  Summary --> Cards[Today credit / payment / net / counts]
  Open --> Customers[GET /customers]
  Customers --> Balance[Customer balance + history]
```

## 4. Manual WhatsApp reminder workflow

```mermaid
flowchart TD
  Customer[Open customer] --> Draft[POST /reminders/draft]
  Draft --> Tone[Choose gentle / firm / festival + hi / en]
  Tone --> Message[Message contains shop + customer + amount only]
  Message --> Link[wa.me link]
  Link --> UserTap[Shopkeeper taps Send in WhatsApp]
```

Manual reminders are not automatic; no message is sent by Udhaar itself.

## 5. Automatic WhatsApp reminder workflow

**Source:** [`diagrams/workflow-whatsapp-reminder.mmd`](diagrams/workflow-whatsapp-reminder.mmd)

```mermaid
sequenceDiagram
  participant Scheduler as Asyncio scheduler
  participant DB as SQLite/Postgres
  participant Reminder as reminders.py
  participant WA as whatsapp.py
  participant Logs as reminder_logs

  Scheduler->>DB: Run daily at 10:00 IST when WHATSAPP_AUTO_SEND=true
  Scheduler->>Reminder: Find due customers
  Reminder->>DB: balance > 0 + oldest active credit >= 30 days
  Reminder->>DB: require phone + whatsapp_opt_in
  Reminder->>Logs: Check no sent reminder for customer + period
  Reminder->>WA: Build approved template params
  alt WHATSAPP_MODE=mock
    WA->>Logs: Record mock-... sent; no message leaves
  else WHATSAPP_MODE=cloud
    WA->>WA: POST Meta WhatsApp Cloud API
    WA->>Logs: Record sent / failed / skipped
  else WHATSAPP_MODE=off
    WA->>WA: Do nothing
  end
  Scheduler->>DB: Enforce unique customer_id + period
```

### Reminder rules
- Opt-in only; `WHATSAPP_REQUIRE_CONSENT=true`.
- One reminder per customer per month; unique `reminder_logs(customer_id, period)`.
- Message contains only shop name, customer name, `₹amount`.
- `mock` is default; `cloud` requires Meta credentials + approved template.
- Manual `wa.me` drafts are separate and always require shopkeeper tap.

## 6. Graftcode workflow

**Source:** [`diagrams/workflow-graftcode.mmd`](diagrams/workflow-graftcode.mmd)

```mermaid
flowchart TD
  Dev[Developer / AI] --> Run[Run gg.exe]
  Run --> Module[Load graftcode/udhaar-service]
  Module --> Meta[Read pyproject.toml]
  Module --> Analyze[Analyze public class + methods]
  Analyze --> Graft[Generate strongly typed Graft]
  Graft --> Install[Package manager install]
  Install --> Call[Call UdhaarService like local code]
  Call --> Service[UdhaarService]
  Service --> Parser[app.parser]
  Service --> Reminder[app.reminders]
```

### Commands

```powershell
.\gg.exe --runtime python `
  --modules .\graftcode\udhaar-service `
  --port 18080 `
  --httpPort 18081 `
  --corsAllowedOrigins http://localhost:5173,http://127.0.0.1:5173
```

Open `http://localhost:18080/GV`. Copy the generated package-manager command from Vision. Optional `--projectKey YOUR_PROJECT_KEY` gives stable registry URLs + portal + MCP. See `GRAFTCODE.md`.

## 7. GitHub + Fly deployment workflow

**Source:** [`diagrams/workflow-github-fly.mmd`](diagrams/workflow-github-fly.mmd)

```mermaid
flowchart TD
  Clone[C:\Users\Abhinav\udhaar1] --> Tests[python -m pytest backend\tests]
  Tests --> Build[npm run build in frontend]
  Build --> Commit[git add + git commit]
  Commit --> Push[git push origin main]
  Push --> GitHub[GitHub Youngmaster0304/udhaar1]
  GitHub --> Deploy[fly deploy --remote-only -a udhaar-abhinav-jha]
  Deploy --> Health[GET /health]
  Health --> Live[https://udhaar-abhinav-jha.fly.dev]
```

### Push

```powershell
cd C:\Users\Abhinav\udhaar1
git add .
git commit -m "message"
git push origin main
```

Do not commit `backend/.env`, `gg.exe`, `.graftcode/`, `node_modules`, `.venv`, `dist`, or secrets.

## 8. Current verification

- Backend: `python -m pytest backend\tests` → **86 passed**.
- Frontend: `npm run build` → verified.
- Graftcode: `gg.exe --graftOnly` → generated `udhaar-service` v1.0.0.
- Fly: `fly deploy --remote-only` → machine started, health check passing.
- Live health: `https://udhaar-abhinav-jha.fly.dev/health` → `ok`, `stt_provider=mock`.
