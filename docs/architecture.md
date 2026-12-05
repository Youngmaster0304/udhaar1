# Udhaar architecture

**Diagram source:** [`diagrams/architecture.mmd`](diagrams/architecture.mmd)

Udhaar is a single-service PWA + API prototype. FastAPI serves the built React app and the API from the same origin. The parser is pure Python; no LLM is required to save an entry. Graftcode is added as an extra local service layer alongside the existing REST API; it does not replace or bypass the app's confidence checks.

## System context

```mermaid
flowchart TB
  Shopkeeper[Shopkeeper / Android phone]
  Shopkeeper --> PWA[React + Vite PWA]

  PWA --> STT[Browser Web Speech API / STT adapter]
  PWA --> API[FastAPI backend]

  API --> Parser[Pure Python Hindi/English parser]
  API --> Ledger[SQLAlchemy ledger]
  API --> Reminder[Reminder builder + scheduler]
  API --> TTS[Sarvam TTS / browser fallback]
  API --> Static[Built PWA static assets]

  Ledger --> DB[(SQLite local / Postgres production)]
  Reminder --> WA[WhatsApp mock / Meta WhatsApp Cloud API]
  Reminder --> Logs[reminder_logs table]

  GraftUser[Any Graftcode consumer] --> GG[Graftcode Gateway gg]
  GG --> Graft[Generated Graft / strongly typed client]
  Graft --> Service[UdhaarService]
  Service --> Parser
  Service --> Reminder

  GitHub[GitHub repo] --> Fly[Fly.io]
  Fly --> API
  Fly --> Volume[(Fly volume /data)]
```

## Runtime components

| Component | Technology | Role |
|---|---|---|
| Frontend | React + Vite + Tailwind PWA | Home, Customers, Yaad, Settings, `/test`, offline PWA shell |
| Backend | FastAPI | REST API, static PWA serving, scheduler, reminder logs |
| Parser | Pure Python | Hindi/English number words, fuzzy names, intent, confidence, clarification |
| STT | Browser Web Speech API + adapters | Transcript source; audio is not stored |
| TTS | Sarvam + browser `speechSynthesis` fallback | Spoken confirmation |
| Ledger | SQLAlchemy + SQLite/Postgres | Shops, customers, credits, payments, undo |
| WhatsApp | `mock` or Meta Cloud API | Consent-aware reminders; mock sends nothing |
| Graftcode | `gg` + generated Graft | Expose `UdhaarService` to any language; existing REST stays intact |
| Deploy | Docker + Fly.io / Render | Single-service app, persistent data |

## Request flow

```mermaid
sequenceDiagram
  participant U as Shopkeeper
  participant P as PWA
  participant S as STT
  participant A as FastAPI
  participant Parse as Parser
  participant DB as SQLAlchemy DB
  participant T as TTS

  U->>P: Speak utterance
  P->>S: Recognize Hindi/English
  S-->>P: transcript + alternatives
  P->>A: POST /parse
  A->>Parse: parse_utterance
  Parse-->>A: intent, customer, amount, confidence, clarification
  A-->>P: safe decision

  alt Needs clarification
    P->>U: Ask repeat / choose / confirm customer or amount
  else Confident
    P->>U: Show confirmation + 3-second auto-save + Undo
    P->>A: POST /entries
    A->>DB: Insert active credit/payment
    A-->>P: saved entry + balance
    P->>T: Speak confirmation
    P->>U: Show saved + Undo
  end

  opt Undo
    P->>A: POST /entries/{id}/undo
    A->>DB: Mark undone + undone_at
    A-->>P: restored balance
  end
```

## WhatsApp reminder flow

```mermaid
flowchart TB
  Start[Daily scheduler / manual run] --> Load[Load active customers + entries]
  Load --> Due{balance > 0 AND oldest credit >= 30 days?}
  Due -- no --> Skip[Skip]
  Due -- yes --> Consent{valid phone AND whatsapp_opt_in?}
  Consent -- no --> Skip
  Consent -- yes --> Dedup{reminder_logs has sent for customer + period?}
  Dedup -- yes --> Skip
  Dedup -- no --> Message[Build reminder: shop + customer + amount only]
  Message --> Mode{WHATSAPP_MODE}
  Mode -- mock --> Mock[Record mock-... sent row; no message leaves]
  Mode -- cloud --> Cloud[POST Meta WhatsApp Cloud API with approved template]
  Mode -- off --> Disabled[Do nothing]
  Mock --> Log[(reminder_logs)]
  Cloud --> Log
  Cloud --> Retry[On failure record failed; no duplicate retry inside run]
```

Manual reminders are different: `/reminders/draft` returns text + `wa.me` link; the shopkeeper still taps Send in WhatsApp.

## Data model

```mermaid
erDiagram
  SHOPS ||--o{ CUSTOMERS : has
  SHOPS ||--o{ ENTRIES : has
  CUSTOMERS ||--o{ ENTRIES : has
  SHOPS ||--o{ REMINDER_LOGS : has
  CUSTOMERS ||--o{ REMINDER_LOGS : has
  SHOPS ||--o{ UTTERANCE_LOGS : has
  CUSTOMERS ||--o{ UTTERANCE_LOGS : optional

  SHOPS {
    int id PK
    string name
    string name_hi
    string language
    datetime created_at
  }
  CUSTOMERS {
    int id PK
    int shop_id FK
    string name
    string name_hi
    string phone
    string language
    bool whatsapp_opt_in
    datetime created_at
  }
  ENTRIES {
    int id PK
    int shop_id FK
    int customer_id FK
    string kind
    int amount
    string status
    string source
    text transcript
    float confidence
    datetime created_at
    datetime undone_at
  }
  REMINDER_LOGS {
    int id PK
    int shop_id FK
    int customer_id FK
    string period
    string phone
    int balance
    string status
    string provider
    string provider_message_id
    text error
    datetime created_at
    datetime sent_at
  }
  UTTERANCE_LOGS {
    int id PK
    int shop_id FK
    int customer_id FK
    text transcript
    text alternatives
    float confidence
    bool was_corrected
    string intent
    int amount
    bool saved
    datetime created_at
  }
```

Notes:
- `entries.kind` is `credit` or `payment`; `amount` is whole rupees > 0; `status` is `active` or `undone`.
- Balance = active credits − active payments.
- `reminder_logs` has unique `(customer_id, period)`; `period` is `YYYY-MM`.
- `utterance_logs` stores transcripts, not audio.

## Graftcode layer

```mermaid
flowchart LR
  Dev[Developer / AI agent] --> GG[.\gg.exe runtime=python modules=graftcode/udhaar-service]
  GG --> Analyze[Analyze Python module + pyproject.toml]
  Analyze --> UGM[Unified Graft Model]
  UGM --> Graft[Generated Graft package]
  UGM --> MCP[MCP endpoint when project key / portal is used]
  Graft --> Service[UdhaarService]
  Service --> Parser[app.parser]
  Service --> Reminders[app.reminders]
  Service -. optional alongside .-> REST[FastAPI REST]
```

`graftcode/udhaar-service/udhaar_service.py` exposes `UdhaarService`. It is intentionally pure: `health`, `parse_utterance`, `extract_amount`, `detect_language`, `build_reminder`, `whatsapp_link`. It does not change the database or save entries.

Current Fly Docker image runs FastAPI. The Graftcode `gg.exe` is a local Windows binary in the repo working tree but is gitignored and not copied into the Fly image. Run Graftcode separately when needed. See `GRAFTCODE.md`.

## Deployment

```mermaid
flowchart TB
  GitHub[GitHub udhaar1] --> Push[git push main]
  Push --> FlyDeploy[fly deploy --remote-only]
  FlyDeploy --> Build[Remote Docker build]
  Build --> FastAPI[FastAPI app]
  Build --> PWA[Built React PWA]
  Build --> Static[/app/static]
  FastAPI --> Static
  FastAPI --> Volume[(Fly volume udhaar_data at /data)]
  FastAPI --> Health[GET /health]
  Health --> Fly[Fly checks]
```

- Fly app: `udhaar-abhinav-jha`
- Live: `https://udhaar-abhinav-jha.fly.dev`
- Region: `sin`
- `DATABASE_URL=sqlite:////data/udhaar.db`
- Fly volume: `udhaar_data` mounted at `/data`
- Always-on: `min_machines_running=1`, `auto_stop_machines='off'`
- Render alternative: `render.yaml`
- Local Docker: single service, `PORT`, `/health`

## Secrets and privacy

- No secrets are committed. `.env` / `.env.local` are gitignored.
- `SARVAM_API_KEY` is deployed as a Fly secret; not read from repo at runtime in Fly.
- `WHATSAPP_ACCESS_TOKEN` and `WHATSAPP_PHONE_NUMBER_ID` are only needed for `WHATSAPP_MODE=cloud`.
- No audio is stored. No login/auth. Seeded demo data only. Do not put real customer data on the public demo.
- API keys in a local cloned `backend/.env` remain local and are not pushed to GitHub.

## Known limits

- No production auth or tenant isolation.
- WhatsApp `mock` mode sends nothing; real delivery needs Meta credentials + approved template.
- No cloud Indic STT configured; browser STT quality varies.
- SQLite is fine for demo; use Postgres for production.
- Graftcode project key is optional; local mode uses a temporary registry URL unless a stable project key is configured.
