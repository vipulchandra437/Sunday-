# V2-3 — isolated hosted smoke ingress and sign-out hardening
2027-01-02 IST. Owner requested completion of safe remaining work without their participation.
Baseline branch 0ed6c403caf554ebd3f35e68f4b63bbdfb19cafb; main
0bdf2abedef8ea11d03d716264688eb2224e87f5. Verified all 44 existing V2 blobs against GitHub tree.
Re-read AGENTS, legacy phase status/progress, decisions, security, closure issues, V2 checkpoint,
README, lab/hosted runbook. No credential received; actual cloud dashboard auth remains blocked.
No installs, external service calls, account changes, paid service, deployment, real device,
new provider, legacy code or threshold change. All tests ran in the isolated cloud workspace.

## Findings and changes
- Confirmed with failing-first ASGI tests that the prior smoke ingress trusted Content-Length:
  oversized or mismatched body, duplicate Origin/Authorization/Content-Length, encoded body,
  and duplicate JSON keys reached mock outbound requests. This proves an application-level
  validation gap in the ASGI test path, not that Render/Uvicorn accepts those wire-level requests.
  New dedicated ASGI guard rejects duplicate/ambiguous security headers, transfer/content encoding,
  invalid origin, non-JSON, non-object or ambiguous JSON, byte-length mismatch and >4096 bytes.
  It reads at most 4096 bytes into its own buffer, enforces a 5-second body collection deadline,
  refuses disconnected uploads, and replays only validated input into existing Pydantic routes.
  Security/no-cache headers are retained on guard refusals. Does not replace proxy/server limits,
  TLS, abuse protection, auth, durable admission or a real hosted security test.
- Confirmed in a failing-first JS harness that sign-out was disabled while a greeting was in flight,
  and stale completion could overwrite later session state. Sign-out remains available. It aborts
  the browser wait, clears tab credentials/display, and uses request identity to discard stale
  results and errors without re-enabling another request's controls. It does NOT revoke tokens
  remotely, cancel a server/provider request already dispatched, or refund a reservation.
  The UI explicitly warns that a dispatched request may still finish and consume quota.
  Uses modern AbortSignal.any/timeout; actual device/browser compatibility remains unverified.
- No new runtime packages, endpoints, provider quota changes, migrations, or live actions.
  No general-purpose chat or real computer execution is enabled.

## Actual verification
| Check | Result |
|---|---|
| Original baseline | PASS 79 Python tests, 2.305s |
| Failing-first ingress suite | FAIL as expected, 9 unittest failure assertions in 2 new regression methods |
| Failing-first JS state harness | 1 passed, 2 failed as expected |
| Corrected Python suite | PASS 3 x 82 tests; 2.192 / 1.785 / 2.835s, no failures/errors/skips |
| Added ingress coverage | PASS 3 test methods: length/ambiguity; duplicate headers/JSON; ASGI chunk, timeout, disconnect and valid body |
| Synthetic UI harness | PASS 3/3 Node tests, stale response protection, no retry, consent/request shape |
| React web client | PASS 8/8 Node tests, TypeScript/Vite production build (1.85s) |
| Embedded PostgreSQL | PASS 15/15 Node tests incl 2 parent suites (13 subchecks); 4.974s |
| Smoke JS syntax | PASS node --check |
| Python dependency consistency | PASS pip check; AST parse 15 files |
| Hosted accounts, JWT/RLS, provider latency, actual billing and Render | BLOCKED / NOT RUN — secure access and live checks needed |
| Real browser/mobile/independent/manual acceptance | BLOCKED / NOT RUN, no browser download authorized |

Known Starlette TestClient compatibility deprecation and npm http-proxy config warning remain.
Tests use local ASGI/mock responses and a Node fake DOM, not real browser execution, account
isolation, latency or live cloud acceptance evidence. No claim of production readiness.
Original Phase 2 remains CONDITIONAL; original Phase 3 NOT AUTHORIZED. V2-3 lab verified,
live acceptance BLOCKED; V2-4 is not started because the stage exit gate remains unsatisfied.
Next: verified free accounts and secure authentication, dedicated hosted migration and negative
tests, isolated Render deploy, then a single approved fixed synthetic greeting and measured
latency. Use V2_3_SANDBOX_RUNBOOK.md; do not self-certify acceptance.
