# SUNDAY V2-3 — cloud integration lab verification
Date: 2027-01-02 IST. Verified base 34b2fe35c6bb976112e51e65235b8fff27c6593a,
legacy main 0bdf2abedef8ea11d03d716264688eb2224e87f5; 26 existing V2 files identical to GitHub.
Owner approved V2-3 and test-only PGlite cloud dependency installation. No live provider invocation,
cloud account, credentials, network deployment, external user data, laptop, paid service, or real action.

## Technology verification (official docs checked 2027-01-02; account-specific facts UNKNOWN)
- Groq API: [structured outputs](https://console.groq.com/docs/structured-outputs) lists strict support
  for openai/gpt-oss-20b, no streaming/tool use with structured output. [Model page](https://console.groq.com/docs/model/openai/gpt-oss-20b)
  also lists paid token pricing; [billing](https://console.groq.com/docs/billing-faqs) distinguishes
  Free and paid Developer tiers, and [limits](https://console.groq.com/docs/rate-limits) are organization-specific.
  Candidate only, not a guarantee of a free request. Confirm account actually Free, no payment/upgrade
  or billable route, model allowed, exact budgets and data controls before any live use.
  [Data policy](https://console.groq.com/docs/your-data) describes limited reliability/abuse retention
  and ZDR settings; require owner consent, verify settings and send synthetic inputs first.
- Supabase [pricing](https://supabase.com/pricing) lists a free plan with 500 MB database, 50k MAU,
  5 GB egress and inactivity pause; plan can change and owner eligibility unknown. [Auth getUser](https://supabase.com/docs/reference/javascript/auth-getuser)
  supplies remotely validated identity; [RLS](https://supabase.com/docs/guides/database/postgres/row-level-security)
  is required for exposed tables. Public key plus user bearer only; do not use privileged service key.
- Render [free hosting](https://render.com/docs/free) documents idle suspension after 15 minutes,
  roughly minute-scale restart and ephemeral local disk; unsuitable for guaranteed instant or
  production operation. No deployment or keep-awake traffic. Need externally durable quota/task
  state and real hosted tests before deployment. This lab does NOT migrate existing task journal
  to PostgreSQL or implement a hosted admission authority.
- Gemini/vision, OpenRouter/fallback, streaming, full chat UI, private memory/RAG and Windows bridge
  deferred; no hidden fallback, tool access, recording or cloud cost incurred by this lab.

## Implementation decisions and constraints
- `cloud_lab.py`: fixed Groq endpoint/model, server-generated JSON-schema chat body, 1000-character
  input, 256 max completion tokens, 64KiB bounded response, explicit true consent + synthetic flag,
  no tool definitions, no stream, one request per attempt, timeout config, no redirects/retries,
  no raw upstream error or credentials in responses. Transport strictly exact HTTPX MockTransport;
  no live runtime factory/config or endpoint is added. Arbitrary response text is untrusted;
  no action can execute from it. No fake assistant installed in UI.
- Proposal validator only returns independently derived exact deterministic allowlisted plan
  on strict schema equality; no arbitrary model-originated execution, no coverage expansion.
- `cloud_quota.py`: dedicated private SQLite quota file, owner/config/version binding, fixed UTC
  minute/day buckets (defaults 2/min, 20/day, 40k local units/day); pre-dispatch atomic reservation,
  count failures, reject rollback and mismatched limits/owner/unrelated database. Local units =
  serialized request UTF-8 bytes plus max completion; not real token usage, price or strict rolling
  provider limit. Single-flight only per lab instance. Hosted restart-safe/global quota remains
  mandatory before live mode; no automatic retry or paid fallback.
- Supabase protocol: configured project reference and owner UUID; Auth user lookup on every
  operation, owner-scoped select/write/delete, write consent, explicit response checks; reject
  other owner and invalid preferences; only two constrained enums (language and theme). Delete
  checks independent subsequent listing; unknown mutation outcome not retried. No raw chat,
  secrets, screen content, account email or personal data is stored. The preference migration
  enables/forces RLS with distinct read/insert/update/delete owner policies, grants only authenticated
  CRUD, constraints and FK cascade. Single-owner enforcement in app candidate, tenant isolation in
  database. Test harness uses synthetic auth.uid shim/session role; hosted OAuth/JWT, RLS grants,
  auth signup restrictions, session expiry/revocation and real PostgREST contract NOT verified.
- PGlite 0.6.4 is approved development-only dependency; embedded PostgreSQL reported 19.0 wasm32.
  Not an extra production database. No Python or frontend runtime package installed this stage.

## Actual test matrix
| Check | Status | Evidence |
|---|---|---|
| Baseline | PASS | 47 Python tests, 1.698s |
| Backend/lab suite | PASS | final 3 x 69 tests, 2.405 / 1.603 / 1.679s, 0 failures/errors/skips, rc=0 |
| 22 additions | PASS | quota reservation across 32 concurrent attempts, limits and restarts, rollback, unrelated DB, config mismatch; strict external consent, bounded response, no live transport/retry, timeout/redaction, single-flight; exact plan grounding; owner-scoped preference protocol, consent and receipts |
| PostgreSQL migration execution | PASS (embedded only) | PGlite actual SQL + 8 subchecks, Node reports 9/9 incl parent, 4.192s, exit 0: RLS enabled/forced; anon and missing identity denied; own CRUD/upsert; cross owner read/write/delete blocked; owner transfer rejected; enum/uniqueness constraints; owner delete; FK cascade |
| Database test dependency audit | PASS | npm audit found 0 vulnerabilities at check time, rc=0 |
| Web regression | PASS | TypeScript + Vite 7.3.8 build 1.41s; 8/8 web client tests |
| Local mock overhead | MEASURED | 100 synthetic Groq protocol+SQLite reservations, p50 0.389 ms / p95 1.706 ms, cloud Linux; no networking or inference; not user-facing latency |
| Groq live model, free account and real quotas | BLOCKED/NOT RUN | no account/key/activation; real transport explicitly unavailable |
| Supabase hosted schema/Auth/PostgREST | BLOCKED/NOT RUN | no hosted account, no credentials, no deployment; embedded results not hosted proof |
| Hosted durable task/quotas, auth UI, memory beyond prefs | PENDING | no runtime wiring, no migration of existing journal, no hosted quota enforcement |
| Browser/PWA/human acceptance | BLOCKED | prior owner declined browser download, no repeated attempt; original Phase 2 manual+independent gate unchanged |

Existing Starlette HTTPX compatibility deprecation warning persists. Synthetic performance not a
comparison with Skydive or provider speed. No guarantees of future free tier, latency, or security.
No generated node_modules, database, tokens or credentials committed.

## Activation blockers / owner decision
1. Confirm existing Groq and Supabase free accounts (or separately authorize creating them), and
   Render only if later hosting needed. No card/paid upgrade. Never paste API keys into chat/GitHub.
2. Verify dashboard plan, account model limits, ZDR/privacy handling, and explicit synthetic-only
   live smoke approval; secure server secret injection only. Implement hosted atomic admission
   before actual calls / ephemeral host, production account auth, request timeout/cancellation,
   and restricted deployment. No generic network enable flag or developer bearer exposure.
3. Apply migration only to dedicated approved sandbox, test actual JWT/RLS isolation and preference
   deletion with separate test identities; disable public signup and verify revocation.
4. Measure real inference latency and multilingual quality, actual quotas and failure behavior.
   Restore full browser and independent/human acceptance; no Phase 3 or real-device waiver.
V2-3 lab implemented; live activation/acceptance BLOCKED. Next stage not started.
