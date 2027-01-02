# V2-3 hosted synthetic smoke candidate — verification
2027-01-02 IST. Baseline branch 28c9fe5e6f9d15272fd37a9f69cf1e1bb23d3d7f;
legacy main 0bdf2abedef8ea11d03d716264688eb2224e87f5. Verified all 35 existing V2 files matched remote,
re-read legacy AGENTS/phase/progress/decisions/security/final issue registry and V2 roadmap/evidence.
Owner reports key/URL/Free Supabase project ready and approved secure integration. No account
inspection, secret receipt, external data transfer, real provider call, hosted migration or deployment.

## Confirmed implementation
- Separate sandbox app factory, no developer task routes, no arbitrary prompts, no real devices.
  Only fixed synthetic greetings, explicit consent and fixed Groq model, strict output, no tools,
  no redirects/retries/automatic fallback, bounded request and response. Same-origin POST check,
  no cookies/client persistence, no cache/referrer, CSP and frame restrictions.
- Supabase password grant for one configured email, then authenticated user lookup confirms exact
  UUID and email; repeat before each reservation. Returns access token only; no refresh token,
  password is sent only to Supabase, never Groq. In-memory tab sign-out is NOT remote revocation.
  Short local login throttle only, no proven distributed abuse protection or expiry handling.
- Separate PostgreSQL private singleton admission, disabled by default; user identity from
  auth.uid(), narrow SECURITY DEFINER function (empty search_path, explicitly schema-qualified
  private table, explicit execute grant, no parameters or dynamic SQL). Row lock and server clock,
  fixed 60s gap, 5 attempts/day UTC and 10 lifetime; reserves before dispatch; failures consume
  capacity. Neither user nor app can reset ledger; no per-request user-controlled quota.
  SQL security-definer needed because caller must not read or change private table.
- App requires explicit free-plan and synthetic-approval attestations, HTTPS Render origin
  and fixed project hostname. They are not actual provider account verification. Only isolated
  prototype; never start dev app on public host. UI source rendered as static shell (no fake
  response); actual browser not run. No new install: httpx existing dev dependency promoted
  to runtime for isolated sandbox (already installed). No dependency files or secrets added.
- Official Supabase [database functions](https://supabase.com/docs/guides/database/functions)
  and [Auth getUser](https://supabase.com/docs/reference/javascript/auth-getuser) reviewed for
  narrow RPC and remotely validated identity. Live contract, RLS/Auth/revocation and quota
  concurrency must be verified on actual sandbox before inference.

## Actual tests
| Check | Result |
|---|---|
| Python suite | PASS 79 tests x3, 2.685 / 2.775 / 1.966s, 0 failures/errors/skips. 10 new tests using MockTransport, no real calls. |
| New app checks | PASS strict env/flags, old dev API isolation, public static no secrets/CSP, login and no refresh leakage, wrong user/origin/consent/auth denied, oversized body, denied quota, exact synthetic request/credential isolation, malformed and provider errors no retry. |
| Embedded PostgreSQL | PASS 15/15 Node tests incl 2 parent suites (13 subtests), 7.819s; existing preference RLS + new admission default-disabled, anon/other/no identity denied, direct ledger read/write denied, cooldown, daily/lifetime cap, clock/owner removal. Embedded sequential isolation tests, NOT hosted concurrency proof. |
| Browser script syntax | PASS Node --check; not browser execution |
| Actual hosted credentials/privacy/free plan | BLOCKED not yet verified; no credential handling by agent |
| Real Supabase RPC, JWT/RLS, tenant isolation, account revocation | NOT RUN; no hosted migration/account action |
| Real Groq inference/latency/cost | NOT RUN; no provider calls |
| Actual Render deployment | NOT RUN; separate explicit approval required |
| Desktop/mobile and independent acceptance | BLOCKED unchanged, no browser download or Phase 3 authorization |

Existing Starlette HTTPX TestClient warning unchanged. Test app constructed in process using
mock responses; not a claim that a live login or API call succeeded. SQL was executed in PGlite
only. Runtime HTTP path is fixed and guarded but not live-certified; cost cannot be guaranteed
by quotas alone. Need actual account plan verification, durable hosted RPC and live auth/negative
checks, review and explicit sandbox deployment/synthetic approval. See V2_3_SANDBOX_RUNBOOK.md.
No V2-4 or Phase 3, no legacy code or main change.
