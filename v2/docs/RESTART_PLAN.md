# SUNDAY V2 — Clean-start decision and progress
Date: 2027-01-02 (IST). Owner selected a new V2 branch and clean v2 folder in existing repository, preserving main. Reference main 0bdf2abedef8ea11d03d716264688eb2224e87f5 (prior M0 docs PR merged with authorization; original Python source unchanged). Implementation of local cloud-workspace simulation foundation only; no deployment, new service, AI inference or real computer use. Original Phase 2 CONDITIONAL and Phase 3 NOT AUTHORIZED.

## Source understanding and reuse decisions
Read all 42 Python application modules under src/sunday (9,134 lines by split on newline) at reference commit. Entire tracked inventory: 719 blobs, 72 named test modules plus two other .py test support files; 313 total Python files include historical recovery/diagnostic scripts. Did not execute old source or copy root diagnostics/private evidence to new project. Original repository remains authoritative for its history. Reboot is a clean architecture, not wholesale copy or deletion.

| Existing subsystem | Finding | V2 decision |
|---|---|---|
| App, theme, task card, activity panel, approval dialog, main entry | Windows CustomTkinter local chat/preview, trusted local approvals | New responsive PWA + separate visible Windows tray/approval UX; preserve stop/deny defaults, don't port old UI |
| brain providers, context, session | loopback Ollama/LM Studio; mock; in-memory session with cancellation | New callback-free provider interface, eligible API adapter, explicit consent/privacy/quotas; no local model fallback; keep strict schemas and bounded context |
| intent, planner, schemas, semantic_validator | multilingual deterministic matching and structured planner; independent grounding; extensive hard-coded language logic | Fresh contracts and bounded route/repair, original examples/tests as regression not independent acceptance; no reconstructing existing proprietary UI |
| registry, policy, approval, executor, verification | typed simulation registry, deterministic policy, exact bound TTL/one-use approval, simulator and readback | Separate simulation/real registry and cloud/local authority; deny unknown, local confirmation and fresh target check, independent outcome; no real execution in foundation |
| task_manager, resources | one active task, in-memory lifecycle, resource guard for local LLM | New durable Postgres job state/lease + local SQLite receipt journal; resource guard mainly for lightweight agent; no duplicate mutations |
| mock tools + SimulationState | all 25 old tools simulated; no real OS actions | V2 initial 2 imaginary capabilities, allowlist; actual future capability slice independent review |
| services/audit | bounded redacted in-memory activity | durable redacted metadata only once auth/DB ready; no raw content by default |
| memory, voice, platform_win | markers, not actual implementation | opt-in memory with PostgreSQL/pgvector; scoped voice and real adapter work only in later gates |

Original evidence: historical 1085 offline tests and 95.8% V2/171 of 171 safety, not current commit or new product certification. Manual GUI and independent acceptance blocked. The prior attempt to refresh legacy tests was interrupted with pip package download blocked by environment policy (files.pythonhosted.org); git TLS verification failed on direct clone; used authorized GitHub connector to read source. No disabling TLS, no installs on user's laptop. New prototype ran using preinstalled cloud packages and stdlib unittest. New tests are development tests, not independent.

## New direction and selected baseline
Generic computer-use experience: responsive phone/laptop client; API-hosted thinking, existing lessons but clean Python/FastAPI module boundaries; cloud orchestrator, PostgreSQL/Supabase Auth, pgvector opt-in with lexical retrieval first, private storage and bounded process cache; lightweight Windows standard-user agent using validated UIA/Playwright/OCR and local SQLite receipt journal. Retain zero additional cost; Groq GPT-OSS 20B candidate, Qwen 3.8 27B challenger, explicit tested free OpenRouter fallback, optional consented redacted Cloudflare vision. Redis deferred. Render free prototype with sleep/availability constraints. No real service accounts/keys/provisioning here. No claim of competitor latency or copied design.

## Stage gates
| Stage | Deliverable | Status |
|---|---|---|
| V2-0 | Clean API-first typed simulation preview, deterministic exact EN/HI/HG fixtures, cancel & expire, verified result, basic dev bearer auth; leave main intact | implemented, local cloud tests green |
| V2-1 | Durable simulation queue/SQLite test adapter + versioned job schema, public data minimization, concurrency/crash tests; app auth boundary and test-only identity | implemented and verified in cloud simulation scope; no external service |
| V2-2 | Original responsive React/TS PWA, progress, simulation badges, cancel; API consent/permissions; browser tests | implemented; build/API tests PASS; browser acceptance BLOCKED |
| V2-3 | Approved API provider/quotas/redaction/structured plan validation and free sandbox Postgres/Auth, memory privacy/account verification | lab implemented; embedded SQL + mock protocol PASS; live account/credentials/host BLOCKED |
| V2-4 | Authenticated outbound *simulated* device bridge, local stop, replay/expiry/revoke/lease and crash proof; owner laptop footprint later | pending |
| V2-5 | Per-capability real computer control only after new and original acceptance/scope decision and explicit Phase 3/real approval; read-only first | not authorized |
| V2-6 | Advanced workflow/memory/voice/recovery and release checks | pending |

Derived from approved master blueprint v2 and roadmap; labels above track new branch progress, not historical phase renumbering. Reconcile user-approved revised acceptance before any release; no implicit waiver or migration of score. Each stage needs evidence. Original AGENTS/security requirements remain relevant; do not bypass no-install, no-cost and per-capability gates. No public developer-token deployment; real pairing/auth/permissions must replace prototype before external access.

## Executed verification
Cloud Linux runner Python 3.12.16; installed FastAPI 0.141.1, Starlette 1.6.0, Pydantic 2.13.4, HTTPX 0.28.1, Uvicorn 0.52.1.
`cd v2 && PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v`: **18 tests ran, 18 passed, 0 errors/failures, 0 skipped, 0.504s**, exit 0. Tested auth for all routes, truthfully labeled health, strict request/target shape, redaction of invalid extra body, narrow multilingual exact phrases, quoted/compound/destructive rejection, explicit preview and verified simulated window list/focus, duplicate and concurrent same-task dispatch, cancellation, expiry, false verification, immutable receipt, unknown ID and bounded capacity. Python AST parse of all five .py files also passed. One environment deprecation warning from Starlette TestClient about httpx vs httpx2; no new dependency installed. This does not prove actual Windows execution, production auth, durable recovery, real mutations, high-load availability, external AI, UI, independent acceptance or free-host performance. No local laptop use; no production code changed outside v2. Prior user-approved M0 report only is already merged to main; new V2 branch stays separate.

## Historical V2-0 limitations (before V2-1)
In-memory single-process lifecycle is deliberately local and ephemeral. Synthetic fixture only; exact matching limited to ten phrases; no language model or conversation history. Dev token is single-owner and not production device/auth. No frontend, cloud database, AI provider, capture, voice or actual Windows adapter. No unsafe control. V2-1 was the next planned step at that checkpoint.


## V2-1 additive checkpoint (2027-01-02)
Owner said go ahead for V2-1. Baseline branch 019a1e271d238d959e97c834f5c7fee32155bef7 and main 0bdf2abedef8ea11d03d716264688eb2224e87f5 verified before changes. Re-read AGENTS, current phase status, closure issue registry, latest audit next action and this roadmap. Verified all eight local cloud files matched remote content before editing. Implemented versioned owner-bound SQLite journal and atomic simulated effect plus verified receipt; preserves state/events across restart, checks expiry/cancel and duplicate execution, rejects unknown database/version, and exposes bounded authenticated recovery list. Retains older in-memory reference for its development tests. Dev startup requires explicit private DB path, owner ID and developer token. No account, dependency install, deployment, external request, live computer control or legacy source modification.
**40 tests passed in each of 3 fresh runs, 0 failures/errors/skips**, AST parse of 7 Python modules/test files, see docs/V2_1_VERIFICATION.md. Synthetic process exit and cross-connection race tests verify rollback and receipt durability only because fixture and receipt are in the same DB transaction. No real-adapter concurrency or production security proof.
Next recommended: V2-2 responsive original PWA with simulation badge, authenticated previews, progress, cancellation and recovery history. No real AI or external host until separate eligibility/permissions and reviewed stage. Independent and human acceptance remain required; original Phase 2 CONDITIONAL, Phase 3 NOT AUTHORIZED.


## V2-2 additive checkpoint (2027-01-02)
Owner approved V2-2 and React/TypeScript build dependency installation in cloud only, then explicitly
declined a headless browser download. Baseline branch 9145c312bb18fcb0f47acf79c4ccdf926e9d661a,
main 0bdf2abedef8ea11d03d716264688eb2224e87f5. Read legacy AGENTS/phase status/progress/decisions/security/final
issue registry, the current V2 checkpoint and design. Original legacy code and gates unchanged.
Implemented original responsive preview console (no live chat inference), ephemeral dev bearer,
same-origin explicit static build routes and restrictive headers, verified receipts, history,
explicit simulation and cancel, pause/cancel pending previews, offline guard, network-only service worker.
No public deployment/device/provider calls. React/TS build passes. 47 Python tests passed x3 and 8
Node client tests passed x2. Initial Vite audit reported critical advisory; patched pinned Vite 7.3.8
audit reports zero vulnerabilities. Actual Chromium launch failed: system shim exists but underlying
binary absent; owner chose no browser download, so browser smoke prepared but NOT RUN beyond launch
and human visual/PWA install acceptance BLOCKED. See docs/V2_2_VERIFICATION.md. No automatic advance
to V2-3 or release; explicit stage approval and unresolved acceptance/security gates remain.


## V2-3 additive checkpoint (2027-01-02)
Owner approved V2-3 development and test-only PGlite installation in cloud. Verified branch
34b2fe35c6bb976112e51e65235b8fff27c6593a, main 0bdf2abedef8ea11d03d716264688eb2224e87f5,
all 26 existing V2 files match remote; re-read legacy audit, safety and phase documents and V2 plan.
Official documentation confirms Groq structured-output model candidate, Supabase RLS/Auth and free-tier
limits, Render free-host cold starts. Actual account eligibility, cost settings, privacy and quotas
unverified. Implemented disabled-by-construction MockTransport protocol lab, strict redacted chat,
exact deterministic proposal grounding, owner/config bound durable SQLite admission, scoped
Supabase Auth + bounded opt-in enum preference CRUD, and PostgreSQL migration. No live transport
or new app routes; real devices and provider remain disabled. PGlite embedded PostgreSQL migration
and eight RLS scenarios passed; 69 Python tests passed x3, 8 web API tests and build passed;
see docs/V2_3_VERIFICATION.md. No paid service, live secrets, external user data, deployment or laptop use.
V2-3 development lab is verified, live acceptance BLOCKED; do not advance to V2-4 automatically.
V2-2 browser acceptance and original Phase 2 human/independent acceptance remain blocked.


## V2-3 secure hosted smoke preparation checkpoint
Owner reported Groq key, Supabase project URL and publishable key ready, and approved secure
integration preparation. Baseline branch 28c9fe5, legacy main 0bdf2abe, verified 35 local V2
files match remote. Added separate hosted synthetic smoke candidate and default-disabled owner-only
PostgreSQL admission RPC (60s gap, 5/day, 10 lifetime). No arbitrary prompt, no developer API
exposure, no actual device. 79 backend/lab tests x3 and 15 embedded PostgreSQL tests green; browser
JS syntax checked only. No live hosting, keys, account inspection, migrations or inference.
See V2_3_SANDBOX_RUNBOOK.md and V2_3_SANDBOX_VERIFICATION.md. Explicit live sandbox approval,
free-plan/settings verification and hosted auth/SQL tests required before external request.

## V2-3 ingress and sign-out hardening checkpoint (2027-01-02)
Owner asked to complete safe offline work while cloud dashboard authentication is unresolved.
Baseline 0ed6c403caf554ebd3f35e68f4b63bbdfb19cafb; main 0bdf2abedef8ea11d03d716264688eb2224e87f5;
44 V2 blobs verified before edits. Fixed confirmed application-level body length/ambiguous
JSON and header validation gap; bounded ASGI ingress/timeout and disconnect handling; fixed
tab sign-out during pending request and stale response suppression. No remote revocation or
provider cancellation implied. Fresh 82 Python tests x3, 8 web client tests, 3 smoke UI state
tests, 15 embedded PostgreSQL tests, web build, pip check and AST passed. Evidence:
docs/V2_3_HARDENING_VERIFICATION.md. Existing free-account/live smoke/browser/independent
gates remain blocked; V2-4 not started; no original Phase 3, deployment or real Windows control.

## V2-3 Vercel deployment probe checkpoint (2027-01-02)
Owner attempted Vercel deployment; build log cloned original main and failed with
PYTHON_ENTRYPOINT_NOT_FOUND. Verified main unchanged and V2 base 47be831, 47 V2 blobs.
Added v2/app.py as a safe hosting-only FastAPI entrypoint and explicit tool.vercel mapping
to app:app. Four new local tests, full 86 Python tests x3 and pip check PASS.
No secrets, dependencies, cloud actions or real tools. Vercel build/actual deployment NOT RUN;
owner must select V2 branch/root. See docs/V2_3_VERCEL_DEPLOYMENT_PROBE.md. Live V2-3,
manual/independent acceptance remain BLOCKED; no V2-4 or Phase 3.
