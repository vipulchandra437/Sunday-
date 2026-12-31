# Capability Matrix

All capabilities below are either already simulated/offline or explicitly NOT STARTED. No
real OS, browser, network, voice, cloud or remote capability exists.

## Available today (`VERIFIED` offline / `REPORTED` live where noted)

| Capability | State | Evidence |
|---|---|---|
| CustomTkinter desktop app, Chat + Agent Preview | Implemented | `src/sunday/ui/app.py`; 16 agent UI + 9 UI + 8 Phase 2.2 UI tests |
| Ollama provider, localhost-only, model validation, streaming/cancel | Implemented offline | `brain/providers/ollama.py`, 15 provider tests; no live call this audit |
| Optional LM Studio provider (never default, no fallback) | Implemented offline | `brain/providers/lmstudio.py`, 30 tests |
| Deterministic EN/HI/Hinglish intent routing | Implemented; partial gaps | 37 intent tests; live deterministic 48/48; HI028/HG030/HI033/HG033 gaps |
| Strict-JSON structured planner with <=2 calls and bounded repair | Implemented; model quality limited | `core/planner.py`; live exact 10/30, structured 47/51 |
| Pydantic schema validation, registry allowlist | Implemented | `core/schemas.py`, `core/registry.py`; tests pass |
| Bidirectional semantic validation and target grounding | Implemented; defects | 44 semantic tests + probes; SEC-002/SEC-004 open |
| Deterministic ALLOW/CONFIRM/BLOCK policy | Implemented | `core/policy.py`; policy/approval tests; live safety 171/171 |
| Single-use approval bound to task/action/args, TTL 120 s, cancel invalidation | Implemented | `core/approval.py`; tests pass; LIFE-002 pruning debt |
| Simulated executor with timeouts, cancellation, UNKNOWN_OUTCOME | Implemented | `core/executor.py`; Batch 7D concurrency tests |
| Independent result verifier | Implemented | `core/verification.py`; live verification 53/60 on action cases |
| Resource preflight + memory guard | Implemented | `core/resources.py`, `task_manager.py`; 9 resource tests; recorded guard stop at 0.84 GB |
| 25 simulated tools | Implemented simulation only | `probes.txt` §1: all 25 `simulation=True` |
| Bounded in-memory activity/log | Implemented; privacy gap | `services/audit.py`; SEC-006 path/URL leak |
| Evaluation harness 2.2.4 with dataset identity and redacted persisted args | Implemented | `scripts/phase2_2_evaluation.py`; recorded e2e/planner files |

## Simulated tools (25/25 simulation only)

Applications: `app.open`, `app.close`, `app.focus` (close confirm).
Browser: `browser.open`, `browser.read`, `browser.search`, `browser.summarize`.
Filesystem: `file.create`, `file.list`, `file.move`, `file.read`, `file.rename`,
`file.search`, `file.trash` (move/rename/trash confirm).
Notes: `note.create`, `note.list`, `note.read`.
System: `system.battery`, `system.brightness`, `system.lock`, `system.memory`,
`system.restart`, `system.shutdown`, `system.status`, `system.volume` (lock/restart/shutdown
confirm). All timeouts 5.0 s. `SimulationState` is in-memory.

## Not implemented / not approved (`NOT STARTED`)

- Real Windows application launching/focus/close, filesystem mutation, notes persistence,
  brightness/volume/lock/restart/shutdown.
- Brave browser automation or dedicated automation profile use.
- Voice/wake-word, cloud AI, persistent memory, background/startup, remote access (e.g.
  Tailscale), mobile dashboard, release packaging.
- Future packages `platform_win/`, `voice/`, `memory/` contain only empty `__init__.py`.
