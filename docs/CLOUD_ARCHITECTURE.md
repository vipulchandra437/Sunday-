# SUNDAY — Cloud & Dashboard Strategy (Phase 0.1, M7)

> **Status: DESIGN_ONLY.** No cloud account, API key, deployment, server or dashboard exists.
> Cloud AI is optional and disabled by default. No paid service is required.

## 1. Zero-budget feasibility

| Capability | Zero-cost path | Cost risk | Verification status |
|---|---|---|---|
| Local inference | Ollama + installed `llama3.2:latest`; LM Studio + installed Qwen3-4B | None | VERIFIED (M1/M2) |
| Speech-to-text | faster-whisper local (model download ~0.15-0.5 GB, later phase) | None | Package installed globally; model NOT downloaded |
| Text-to-speech | Windows SAPI (English voices installed) | None; Hindi needs a decision (U-002) | Partial |
| Browser automation | Playwright + installed Brave, dedicated profile | None | Not installed yet |
| Memory | SQLite (stdlib) | None | Design |
| Remote access (future) | Tailscale personal plan (limits to verify) or outbound tunnel free tier | Plan limits may change; custom domain may cost | **UNKNOWN** (not verified online) |
| Cloud AI (optional) | Free tiers of Gemini API / Groq (if available to the user) | Quotas/eligibility may change; no paid fallback | **UNKNOWN** (official pricing pages could not be fetched in this environment) |
| Dashboard hosting | Served by the local FastAPI app over loopback / private tailnet; no cloud hosting needed | None | Design |

Result: **zero mandatory recurring cost holds.** Every cloud capability is optional; when a
free quota is exhausted or a service is unavailable, SUNDAY degrades to local-only and says so.
It never silently falls back to a paid tier or adds billing.

## 2. Optional cloud AI providers

Candidates (both expose OpenAI-compatible HTTPS endpoints, which fits the provider abstraction):

| Provider | Example models | Auth | Pricing / free tier | Notes |
|---|---|---|---|---|
| **Google Gemini API** | Gemini Flash family (exact current model IDs to verify) | API key | **UNKNOWN** - verify https://ai.google.dev/gemini-api/docs/pricing and rate-limits page at signup time | Strong multilingual (Hindi/Hinglish) quality historically; free tier terms and data-use rules must be read before enabling |
| **Groq** | Llama/Qwen-class hosted models (IDs to verify) | API key | **UNKNOWN** - verify https://groq.com/pricing and console docs at signup time | Very low latency historically; model availability changes often |

> We could not fetch the official pricing pages from this environment (network fetch blocked),
> so no quota numbers, model names or eligibility claims are made here. They must be verified
> by the user from official docs before any account is created. No account or billing was created.

### Cloud usage rules (to be enforced in P7 when implemented)
1. Disabled by default (`SUNDAY_ONLINE_AI_ENABLED=false`). Enabling requires explicit user action and a key.
2. **Per-request consent** unless the user explicitly enables a standing rule (e.g. "use cloud for general chat"); the UI shows when a request goes to the cloud.
3. **Data minimisation:** send only the current request text needed for the answer. Never send:
   full conversation history by default, credentials/tokens, `.env`, microphone recordings, browser profiles/history/cookies, file contents unless the user explicitly shares that document, activity logs, or system identifiers.
4. **Redaction before send:** strip local paths with usernames, emails, phone numbers, long
   token-like strings and anything marked private; if redaction cannot be done confidently, stay local.
5. **Untrusted content stays untrusted** with any provider; the cloud model's output goes through the same schema validation and safety engine as a local model.
6. Cloud is never used for: CONFIRM/BLOCK-tier decisions, approval, safety checks, permission expansion, or silent routing.
7. No automatic paid fallback: HTTP 402/429/quota errors surface as "cloud quota/unavailable" and the task stops or offers local retry.
8. API keys live in `.env` (git-ignored) or Windows Credential Manager (DPAPI); never in the DB, logs, UI or frontend bundle.
9. Cloud providers may log prompts under their own policies - the settings screen must state this before enabling.

## 3. Mobile-friendly web dashboard (future, P10)

### Recommended stack
- **Backend: FastAPI** (Python, async, Pydantic schemas shared with core) running inside the
  laptop's SUNDAY process or as a local sidecar bound to `127.0.0.1` (remote phase: private tailnet interface only).
  REST for commands/queries + WebSocket for live task/status updates. Static PWA assets served by FastAPI.
- **Frontend: React + TypeScript** (Vite build), responsive CSS (mobile-first, breakpoints), PWA
  manifest + service worker for installability on the phone's home screen. No heavy UI framework;
  small bundle; no analytics scripts.
- **Theme:** modern dark navy background with cyan accents matching the desktop design
  (navy base ~`#0B1220`, panels ~`#111A2E`, cyan accent ~`#22D3EE`, success `#34D399`,
  warning `#FBBF24`, danger `#F87171`; accessible contrast, large touch targets).
- Simpler alternative if resources get tight: server-rendered templates + minimal JS. Decision deferred to P10.

### Dashboard areas

| Area | Contents | Mobile notes |
|---|---|---|
| Chat | Send text, see streamed replies, language auto (EN/HI/Hinglish) | Sticky input, streaming tokens |
| Device status | Laptop online/offline, SUNDAY running, provider/model loaded, free RAM, remote connection status | Status chips at top |
| System information | CPU, RAM, disk, battery, uptime (read-only) | Compact cards |
| Brave tasks | Search/open-page tasks and verified results | Cards with links |
| Approved file operations | History of allowed file reads and confirmed move/delete results | Read-only list |
| Task history | All tasks with state, timestamps, verification badge | Filter by state |
| Pending approvals | CONFIRM-tier requests with exact action + arguments, Allow once / Deny | Only non-sensitive ones approvable remotely; sensitive ones show "approve on laptop" |
| Activity logs | Redacted audit trail | Paginated |
| Emergency stop | Big always-visible stop button | Calls local stop endpoint; confirms |
| Settings | Remote devices/revocation, inference mode, cloud opt-in, privacy, startup toggle | Read-only where unsafe remotely |

### API surface (future, indicative)
`POST /api/auth/pair`, `POST /api/auth/token`, `GET /api/status`, `GET /api/system`,
`POST /api/chat` (stream), `POST /api/tasks`, `GET /api/tasks`, `GET /api/tasks/{id}`,
`POST /api/tasks/{id}/cancel`, `POST /api/tasks/{id}/approve` (non-sensitive only),
`GET /api/approvals`, `GET /api/activity`, `POST /api/emergency-stop`, `GET /api/devices`,
`DELETE /api/devices/{id}`. All authenticated, rate-limited, schema-validated, audited.

### Sensitive-data boundaries
- Local storage only for: SQLite conversation memory, activity logs, task history, device keys,
  browser automation profile. No automatic cloud sync of private documents, credentials, microphone
  recordings, full browser profiles or history.
- Cloud/remote receives only: task text, typed results for display, minimal task metadata
  (id, state, timestamps). If Option 3 (cloud relay) is ever used, the cloud holds only
  minimal task metadata and encrypted/signed envelopes; no file contents, no secrets.
- Frontend never receives API keys, `.env` values, device private keys or unredacted logs.
- Security headers: strict CSP, no inline scripts, HSTS when over HTTPS, `SameSite=Strict` cookies or
  Authorization headers with short-lived tokens, CSRF protection, per-device rate limits.
- Remote access stays disabled by default; dashboard binds to loopback until P9 gates pass.

## 4. Not in Phase 0.1

No cloud account, no API key, no billing information, no deployment, no tunnel, no dashboard
code, no frontend dependencies installed. Dashboard and cloud provider work belong to P7/P9/P10.
