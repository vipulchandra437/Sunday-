# SUNDAY V2 — Cloud-first computer-use assistant
Clean-start branch requested by owner on 2027-01-02. The original SUNDAY remains at the repository root; `v2/` is an independent implementation. The goal is an original general computer-use assistant (not a reproduction of another product's proprietary interface, assets or code).

## Status
**V2-3: cloud protocol development lab plus simulation-only API, durable local journal and responsive React/TypeScript web console (browser and live-cloud acceptance BLOCKED). No cloud AI, real device connection, real computer execution, deployment, or production authentication service.** The fixed developer bearer token is a temporary single-owner dev control, not production authentication. Never expose this prototype to the internet. No automatic execution after preview; explicitly call the simulation endpoint. All apps/results are fixtures and visibly marked simulation-only. No dependency installation on the owner's laptop is necessary. This is not a new Phase 2 acceptance result and does not start original Phase 3.

Working:
- API health, exact English/Hindi/Hinglish commands for imaginary window listing and focus of Calculator/Notepad, server-built typed plans, distinct preview and simulation step.
- Deny unrecognized commands and extra fields, developer bearer authentication for every endpoint, redacted validation errors, single-process bounded task store, expiry/cancel, duplicate simulation returns existing receipt, independent fixture verification.
- SQLite journal (explicit developer path), versioned task schema, owner binding, transactional fixture + verified receipt, expiry across restarts, bounded task listing, and durable cancel/replay rejection. No raw commands or tokens persisted. Clock rollback expires outstanding previews and refuses new previews until the clock catches up.
- No model/shell/network/OS/browser/device invocation in the implementation; SQLite is a test adapter, not the intended hosted PostgreSQL service. The in-memory reference remains for isolated tests. Journal capacity can be exhausted and intentionally fails closed rather than discarding receipts. The time and token controls are not production or local device authorization.

## Cloud development testing
On an authorized cloud workspace with the declared dependencies already installed, from `v2/`:
```sh
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
```
Dependencies are listed in pyproject.toml. Do not install on owner's laptop; ask before installing or provisioning in cloud. For explicit isolated loopback developer launch ONLY, set these environment variables (never commit/log the token or journal):
- `SUNDAY_V2_DEV_TOKEN`: a new random ASCII token of at least 32 characters.
- `SUNDAY_V2_DEV_OWNER_ID`: stable non-secret owner identifier (ASCII letters, numbers, underscore or hyphen, 1–64 characters).
- `SUNDAY_V2_DB_PATH`: absolute path to a disposable private SQLite journal in an existing writable directory outside the repository (e.g. private cloud workspace temp storage). Never use an existing unrelated database. Use the same owner identifier and file to recover simulated tasks after restart.

Then:
```sh
PYTHONPATH=src python -m uvicorn sunday_v2.api:create_app_from_env --factory --host 127.0.0.1 --port 8000
```
Use the private dev bearer token with every request. POST /tasks/preview accepts only {"command":"focus calculator"} or other supported full phrases. It returns a task ID and simulation preview. POST /tasks/{id}/simulate runs the fixture only, GET /tasks/{id} returns its receipt, authenticated GET /tasks lists recovery views, POST /tasks/{id}/cancel cancels a preview before execution. GET /health reports simulation-only, device disconnected, cloud AI disabled and checks SQLite journal readiness when using the durable backend. Do not publicly deploy this dev API.

## V2-2 developer web console
A responsive command composer, task history, exact server-generated preview, verified receipts,
explicit Run simulation / Cancel preview, and tab-local Pause & cancel pending are implemented.
Live chat inference, device pairing, real permissions/approval and real actions are NOT available.
The development token is kept in tab memory, not local/session storage, cookies or the service worker.
The shell is public on loopback only; every data API still requires the bearer. The service worker is
network-only with an offline navigation message, never a task cache. Installability and visual UX
remain unverified because the cloud browser executable was unavailable and owner declined download.

Only with dependencies already installed or approved in an isolated cloud workspace:
```sh
cd web
npm ci --ignore-scripts
npm run build
npm test
npm audit --audit-level=moderate
cd ..
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
```
For loopback-only serving, set `SUNDAY_V2_WEB_DIST` to the absolute path of `v2/web/dist`, in addition
to the three developer environment variables above. Start the same FastAPI command and visit
`http://127.0.0.1:8000/` in the cloud development browser. No Vite network server needed.
Never expose this developer-token prototype publicly. Do not commit build output or dependency files
other than the package manifest and lockfile. An optional browser smoke script is
`tests/browser_smoke.py`; it requires an explicitly approved installed Chromium and Playwright.
Run from v2 with `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python tests/browser_smoke.py`
(and optionally set `SUNDAY_CHROMIUM` to an existing browser executable).
See `docs/V2_2_VERIFICATION.md` for executed checks, caveats and pending acceptance.

## V2-3 cloud protocol lab (not active at runtime)
The selected candidates are Groq text inference (`openai/gpt-oss-20b`) and Supabase PostgreSQL/Auth.
They are not activated. `cloud_lab.py` accepts only explicit HTTPX MockTransport; it cannot select
a network transport or access environment credentials. No new runtime routes or UI chat mode are
enabled. The synthetic chat contract requires explicit consent, strict bounded structured output,
single-flight admission, zero retries/fallback, and no tools. Model proposals never create tasks and
must match an independently derived exact supported command. The separate SQLite quota ledger counts
attempts before mock dispatch, binds owner and limit configuration and preserves UTC window counters
across restart. It is not a hosted quota or billing authority.
Supabase protocol tests verify the configured owner's auth identity, use publishable + user token
only, and restrict optional stored preferences to language/theme enums with explicit write consent.
No raw personal memory, prompt persistence or automatic sync. The migration is a candidate
for a separately approved isolated project; it passed embedded PostgreSQL RLS tests, not hosted
Supabase auth, PostgREST or policy deployment checks.

Approved test-only toolchain: from v2 run the Python suite above (HTTPX already in dev dependencies),
then `cd db-lab && npm ci --ignore-scripts && npm test` after dependency installation is approved.
PGlite is test-only and not part of the actual web/Windows runtime. See docs/V2_3_VERIFICATION.md
for specific checks, provider/host source links, and activation prerequisites.

## Next
See docs/RESTART_PLAN.md for source review, status, gates and next stages, and docs/V2_1_VERIFICATION.md for the new durable simulation evidence. New version must independently earn its own acceptance evidence. No legacy success rate is carried forward, no Phase 2 waiver, and no real adapter without explicit owner authorization and security acceptance.


## V2-3 hosted smoke candidate
A separate secure synthetic smoke application is prepared in `hosted_smoke.py` with explicit
operator attestations, fixed prompts and hosted SQL admission. It is NOT deployed or verified
live, and does not replace the existing simulation API. Never expose the developer-token app.
See `docs/V2_3_SANDBOX_RUNBOOK.md` for gated account/SQL/Render setup, and
`docs/V2_3_SANDBOX_VERIFICATION.md` for tests and blockers. No credential belongs in source.

The V2-3 isolated smoke ingress now checks the actual received byte count, unambiguous JSON
and security headers, upload deadline and disconnected uploads before existing schema/auth
checks. Tab sign-out aborts the client wait and discards late responses, but cannot revoke the
remote token or undo a dispatched reservation. Regression evidence:
[hardening verification](docs/V2_3_HARDENING_VERIFICATION.md). No change to live activation gates.

## Vercel hosting probe (no live AI)
For the isolated Vercel hosting check only, select the V2 branch and `v2` root directory.
`app.py` is the explicit FastAPI entrypoint: GET / and /health report hosting-only mode,
with cloud AI, DB and device disabled. No API keys or build/start command overrides needed.
The Render smoke sandbox is separate and not activated on Vercel. Follow the
[deployment probe guide](docs/V2_3_VERCEL_DEPLOYMENT_PROBE.md); hosted build still
requires verification.
