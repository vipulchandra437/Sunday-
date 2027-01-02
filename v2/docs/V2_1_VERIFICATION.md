# SUNDAY V2-1 — Durable simulation journal verification
Date: 2027-01-02 | Scope: V2-1 development-only simulation evidence.
Branch base: 019a1e271d238d959e97c834f5c7fee32155bef7. Legacy main: 0bdf2abedef8ea11d03d716264688eb2224e87f5. Owner approved next stage via "go ahead". Re-read project audit and active V2 checkpoint before changes. No legacy code or history modified. No installation, external database, live provider, actual device, hosted deployment or laptop access. Phase 2 conditional; Phase 3 not authorized.

## Implementation
- New durable SQLite backend with schema/application version, stable single-owner identity, WAL/synchronous FULL, bounded retained task and event journal and explicit developer storage path. Unknown or unrelated database/owner rejected; no automatic destructive migration.
- Only structured allowlisted simulation plans and minimal statuses/receipts are persisted. No raw user command, token or actual screen data. Developer auth required on every API, including bounded recovery list. Durable health checks journal readiness; redacted storage failure response. Token is not production auth.
- States: preview -> completed/cancelled/expired/failed. A single SQLite BEGIN IMMEDIATE transaction serializes claims, checks expiry, performs imaginary fixture action, verifies fixture and commits its receipt. No external side effects. Savepoint rolls back simulated changes if verification or dispatch fails. The durable backend does not publish an intermediate running state; atomic SQLite scope is intentionally different from real execution/leases.
- Persist wall-clock expiry and high-water mark; a backward clock movement expires previews and blocks new ones until clock catches up. Deny repeat cancelled/expired/failed requests; completed repeat returns durable receipt, no redispatch. No silent receipt eviction; capacity default 128 (max 10000) explicitly rejects when full; retention/migration policies are future work.
- Preserve older in-memory dev service and tested API contracts, adding authenticated GET /tasks and explicit SQLite dev startup.

## Actual checks
Cloud runner Python 3.12.16 / SQLite 3.55.0 (preinstalled); FastAPI 0.141.1, Pydantic 2.13.4, HTTPX 0.28.1. No new dependency installs.
Command (run from v2 in cloud): `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v`

| Run | Tests | Failures | Errors | Skipped | Duration |
|---|---:|---:|---:|---:|---:|
| 1 | 40 | 0 | 0 | 0 | 1.258s |
| 2 | 40 | 0 | 0 | 0 | 1.086s |
| 3 | 40 | 0 | 0 | 0 | 1.065s |

All three returned exit 0; AST parsed 7 .py files. Prior 18 V2-0 tests remain and 22 durable backend development tests added. Warning from existing Starlette TestClient about future HTTPX compatibility unchanged; no new dependency installed.

Key evidence:
- Restart/reopen recovers preview, completed verified receipt, cancellation and expired state.
- Duplicate and concurrent 32 same-task execute requests over two service instances dispatch exactly once in each run. 20 cancel-versus-execute races per run: either cancelled/no fixture mutation or verified completion/one fixture mutation; conflicting request blocked. No real OS actions.
- Actual child-process exits: before commit (code 73) leaves preview and zero fixture effects, safe retry commits once; after commit (74) recovers existing receipt and no redispatch. Temporary journal removed by test cleanup.
- Verification failure or dispatch exception rolls back synthetic fixture changes and persists failed state; unknown and backwards-clock checks fail closed.
- Receipt immutability, event trail, no raw command/token columns, owner mismatch, unknown schema, unrelated database preservation, capacity exhaustion, auth on recovery list, durable env factory and redacted storage unavailability checked.

## Caveats and gate
These are development tests on a cloud Linux runner, not independent acceptance, hardware performance, or production durability guarantees. SQLite transaction contains both synthetic fixture effect and task receipt; external Windows actions cannot participate in this transaction. Real execution requires separate durable lease/dispatch/reconciliation protocol, trusted local supervisor and consent, unknown-outcome fail closed, per-capability safety review and explicit authorization. No actual cloud database, API inference, multi-user auth, web UI, task scheduling, real action, embeddings or voice. Journal is unencrypted local synthetic data; use private isolated directory only. Retention, backup and schema migration design still pending. No latency target proof on actual Windows.
V2-1 is implemented/tested within simulation-only scope. Original Phase 2 remains conditional; no independent or human acceptance. Next V2-2 original responsive PWA preview UI, using dev-only auth; preserve main, branch review and future cloud-service/real-control gates.
