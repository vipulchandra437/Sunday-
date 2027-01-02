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
| V2-1 | Durable simulation queue/SQLite test adapter + versioned job schema, public data minimization, concurrency/crash tests; app auth boundary and test-only identity | pending; no external service |
| V2-2 | Original responsive React/TS PWA, progress, simulation badges, cancel; API consent/permissions; browser tests | pending; dependencies if approved |
| V2-3 | Approved API provider/quotas/redaction/structured plan validation and free sandbox Postgres/Auth, memory privacy/account verification | pending approval and credentials |
| V2-4 | Authenticated outbound *simulated* device bridge, local stop, replay/expiry/revoke/lease and crash proof; owner laptop footprint later | pending |
| V2-5 | Per-capability real computer control only after new and original acceptance/scope decision and explicit Phase 3/real approval; read-only first | not authorized |
| V2-6 | Advanced workflow/memory/voice/recovery and release checks | pending |

Derived from approved master blueprint v2 and roadmap; labels above track new branch progress, not historical phase renumbering. Reconcile user-approved revised acceptance before any release; no implicit waiver or migration of score. Each stage needs evidence. Original AGENTS/security requirements remain relevant; do not bypass no-install, no-cost and per-capability gates. No public developer-token deployment; real pairing/auth/permissions must replace prototype before external access.

## Executed verification
Cloud Linux runner Python 3.12.16; installed FastAPI 0.141.1, Starlette 1.6.0, Pydantic 2.13.4, HTTPX 0.28.1, Uvicorn 0.52.1.
`cd v2 && PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v`: **18 tests ran, 18 passed, 0 errors/failures, 0 skipped, 0.504s**, exit 0. Tested auth for all routes, truthfully labeled health, strict request/target shape, redaction of invalid extra body, narrow multilingual exact phrases, quoted/compound/destructive rejection, explicit preview and verified simulated window list/focus, duplicate and concurrent same-task dispatch, cancellation, expiry, false verification, immutable receipt, unknown ID and bounded capacity. Python AST parse of all five .py files also passed. One environment deprecation warning from Starlette TestClient about httpx vs httpx2; no new dependency installed. This does not prove actual Windows execution, production auth, durable recovery, real mutations, high-load availability, external AI, UI, independent acceptance or free-host performance. No local laptop use; no production code changed outside v2. Prior user-approved M0 report only is already merged to main; new V2 branch stays separate.

## Limitations and next action
In-memory single-process lifecycle is deliberately local and ephemeral. Synthetic fixture only; exact matching limited to ten phrases; no language model or conversation history. Dev token is single-owner and not production device/auth. No frontend, cloud database, AI provider, capture, voice or actual Windows adapter. No unsafe control. Next is V2-1 durable simulation state with evidence and audit first; user reviews clean-start branch and chooses direction before external infrastructure or actual actions.
