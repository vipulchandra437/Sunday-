# SUNDAY V2 — Cloud-first computer-use assistant
Clean-start branch requested by owner on 2027-01-02. The original SUNDAY remains at the repository root; `v2/` is an independent implementation. The goal is an original general computer-use assistant (not a reproduction of another product's proprietary interface, assets or code).

## Status
**Foundation V2-0: simulation-only API prototype. No cloud AI, real device connection, real computer execution, deployment, or user authentication service.** The fixed developer bearer token is a temporary single-owner dev control, not production authentication. Never expose this prototype to the internet. No automatic execution after preview; explicitly call the simulation endpoint. All apps/results are fixtures and visibly marked simulation-only. No dependency installation on the owner's laptop is necessary. This is not a new Phase 2 acceptance result and does not start original Phase 3.

Working:
- API health, exact English/Hindi/Hinglish commands for imaginary window listing and focus of Calculator/Notepad, server-built typed plans, distinct preview and simulation step.
- Deny unrecognized commands and extra fields, developer bearer authentication for every endpoint, redacted validation errors, single-process bounded task store, expiry/cancel, duplicate simulation returns existing receipt, independent fixture verification.
- No model/shell/network/OS/browser/device invocation in the implementation. In-memory state is lost on restart; no durable job or authorization store yet. Task capacity can be exhausted and then intentionally fails closed.

## Cloud development testing
On an authorized cloud workspace with the declared dependencies already installed, from `v2/`:
```sh
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
```
Dependencies are listed in pyproject.toml. Do not install on owner's laptop; ask before installing or provisioning in cloud. For explicit isolated loopback developer launch ONLY, set a new random `SUNDAY_V2_DEV_TOKEN` of at least 32 ASCII characters via the environment (never commit/log it), then:
```sh
PYTHONPATH=src python -m uvicorn sunday_v2.api:create_app_from_env --factory --host 127.0.0.1 --port 8000
```
Use the private dev bearer token with every request. POST /tasks/preview accepts only {"command":"focus calculator"} or other supported full phrases. It returns a task ID and simulation preview. POST /tasks/{id}/simulate runs the fixture only, GET /tasks/{id} returns its receipt, POST /tasks/{id}/cancel cancels a preview before execution. GET /health reports simulation-only, device disconnected, cloud AI disabled. Do not publicly deploy this dev API.

## Next
See docs/RESTART_PLAN.md for source review, status, gates and next stages. New version must independently earn its own acceptance evidence. No legacy success rate is carried forward, no Phase 2 waiver, and no real adapter without explicit owner authorization and security acceptance.
