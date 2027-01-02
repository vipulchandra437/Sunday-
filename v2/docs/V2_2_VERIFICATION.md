# SUNDAY V2-2 — web console implementation and evidence
Date: 2027-01-02 IST. Baseline V2 branch 9145c312bb18fcb0f47acf79c4ccdf926e9d661a;
legacy main 0bdf2abedef8ea11d03d716264688eb2224e87f5. Owner approved V2-2 and frontend
dependency installation in isolated cloud, and declined the Chromium download. Scope is
development-only simulation. No public deployment, actual provider or device, paid service, laptop
operations, legacy source modifications, or original Phase 3.

## Decisions (confirmed/verified)
- Original design: responsive dark workspace, desktop sidebar/command area/inspector, mobile stacked
  layout. Only supported deterministic EN/HI/Hinglish commands; no fake model/stream or general chat.
- React 19.2.0, React DOM 19.2.0, TypeScript 5.9.3, Vite 7.3.8 pinned with npm lockfile. Build-only
  toolchain. Node 24.24.0/npm 11.21.3. Installed approved packages in cloud only.
- Same-origin FastAPI static routes only when explicit absolute build path is provided. Public shell
  contains no task data; auth required for every existing data endpoint. No open directory/fallback,
  asset allowlist, symlink rejection, no cache/referrer, CSP (self-only scripts/style/connection),
  no framing/CORS. Developer bearer is not production auth. Token stays in app tab memory; logout
  aborts client request, not a guarantee of server cancellation. No raw commands persisted by app.
- Explicit separate Preview and Run simulation; verified results checked client-side; no auto-run
  or retry. Browser guards are UX defense only; backend safety checks authoritative.
- Pause requests cancellation of pending server previews and disables new actions in that tab.
  It is NOT a global emergency stop, cannot undo completed work, cannot guarantee cancellation
  of in-flight work, and is not real device permission. No device action exists.
- Manifest and network-only service worker, no application cache of history/tokens. Offline nav
  fallback and online refresh guard; mobile installability, actual browser behavior unverified.

## Test matrix — real results
| Check | Result | Evidence |
|---|---|---|
| Existing baseline | PASS | 40 Python tests before changes; 1.022s |
| Backend + web routes | PASS | final 3 runs 47/47, no failures/errors/skips, 1.499/1.381/1.593s, exit 0 |
| Built bundle same-origin serving | PASS | actual compiled JS/CSS fetched by TestClient; authenticated routes remain private |
| API header/asset security | PASS | no cache, CSP/frame headers, reject unknown and symlink assets, no open CORS, absent default UI |
| TS typecheck and Vite production build | PASS | final build 29 modules; JS 206.17 kB (64.98 kB gzip), CSS 6.95 kB (2.16 kB gzip); build 1.60s |
| Client contract tests | PASS | 8/8 Node tests twice, exit 0; malformed/unverified receipts, external paths, bearer request config, duplicate/bounded history, redacted errors |
| npm dependency audit | PASS after fix | initial Vite 7.2.2 audit showed critical advisory; explicit update to 7.3.8; final full npm audit found 0 vulnerabilities |
| Chromium launch | BLOCKED | Playwright 1.62.0 installed; /usr/bin/chromium shim points to missing executable /usr/lib/chromium/chromium (exit 127). No browser flow or screenshot captured. Owner explicitly declined download. |
| Desktop/mobile UX, auth/receipt UI flow, offline, cancel, PWA install | NOT RUN / BLOCKED | opt-in tests/browser_smoke.py prepared; launch failure before checks; no human visual acceptance |
| Live AI, hosted runtime/db, Windows device, actual response latency | NOT RUN / OUT OF SCOPE | no provider/host/device or real action authorized |
| Original Phase 2 manual and independent acceptance | BLOCKED (unchanged) | no waiver or historical result relabeled |

Initial added integration-test regex syntax error was corrected before final three clean runs.
Existing Starlette TestClient HTTPX deprecation warning remains. npm audit is the time-of-run
registry advisory result, not a guarantee against unknown vulnerabilities. Browser smoke source is
not independently verified and may need adjustments once an approved browser is available.
Build products, database, tokens, screenshots and node_modules excluded from git; only source and
lockfile. No screenshots fabricated. No browser dependency installed per explicit owner instruction.

## Open gates
V2-2 implementation and non-browser development evidence are complete; acceptance PARTIAL/BLOCKED
because browser smoke, PWA installation, responsive visual and owner observations were not run.
No production auth/availability or actual user response latency evidence. Do not publicly deploy
the developer-token app, call live AI, or start a real adapter. Next V2-3 requires explicit approval
and service/credential/free-tier verification. Original Phase 2 CONDITIONAL, Phase 3 NOT AUTHORIZED.
