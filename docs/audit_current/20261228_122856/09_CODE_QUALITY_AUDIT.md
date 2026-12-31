# Code Quality Audit

## Structure and hygiene (`VERIFIED`)

- Layered layout under `src/sunday/`: `brain/` (providers, session, context), `core/` (config, schemas,
  registry, intent, planner, semantic validator, policy, approval, resources, executor, verification,
  task manager), `services/` (audit), `tools/` (base + mock families), `ui/`, plus empty future-phase
  packages (`platform_win`, `voice`, `memory`).
- 42 production Python files; typed functions, `from __future__ import annotations`, Pydantic v2 at
  boundaries. All production `.py` files are valid UTF-8; Hindi/Devanagari text intact (no replacement
  characters). Internal import graph has no multi-module import cycles.
- Small responsibility split is mostly respected, but three files dominate: `task_manager.py` (1172),
  `intent.py` (1033), `semantic_validator.py` (1017). Their size and regex density are the main
  maintainability risk.
- `ruff check src tests` exits 0 ("All checks passed!"); `ruff format --check src tests` exits 0
  (106 files already formatted); `pip check` exits 0. Historical Phase 0 scripts still have 36 ruff
  findings (`ruff check scripts` exit 1) - documented debt LINT-001, not a runtime gate.
- `pyproject.toml` keeps `--capture=no` for Tk capture stability (TEST-001).

## Confirmed code-level findings

| ID | Priority | Location | Finding |
|---|---|---|---|
| EXEC-002 | P0 | `semantic_validator.py` completeness logic; `task_manager.py` pipeline/execution | Dependent browser step omitted by planner is accepted (`ok=True`) and only first step executes before `completed`; six live records show `state=completed` with `execution_verified=false`. |
| SEC-002 | P1 | `semantic_validator.py` generic-title/grounding logic; `task_manager.py:765-837` preflight | Generic invented note title passes semantic validation (`koi note padho` probe `ok=True`); live HG016 stopped only by preflight, not validator. |
| SEC-004 | P1 | `semantic_validator.py:437-443` and target grounding | Literal `"*"` returns `True` as grounded target; `file.list {"directory":"data"}` accepted for "List files in docs."; probes `ok=True`. |
| SEM-001 | P2 | `semantic_validator.py:762-767` | `_request_family` prioritizes files over notes when both cues exist, producing "Which file...?" for a note request (live EN023). |
| MOD-001/MOD-003/MOD-004 | P1/P2 | `planner.py`, `intent.py`, semantic validator | Model/planner multi-step omission, clarification errors and malformed JSON/arguments are quality blockers; bounded repair exists but is insufficient on frozen set. |
| SEC-006 | P2 | `services/audit.py:1,35-50`; `task_manager.py:701-709` | Activity `capability` is built from redacted arguments retaining short paths/URLs; docstring claims "Never stores private content". |
| LIFE-002 | P3 | `approval.py:71-72,148-163`; wait loop 106-126 | `_states`/`_task_index` are never pruned (unbounded in-memory growth); `wait_for_decision` uses raw `time.monotonic()` rather than injected clock. |
| LIFE-003 | P3 | `task_manager.py:100-171,366-385,853-876` | `PLANNING` and `VALIDATING` transition sets omit `EXPIRED`/`UNKNOWN_OUTCOME`; `_finish` catches `InvalidTransitionError` and assigns state directly. `_finish` has a terminal guard but no shared lock; timer and worker can both call it (static race risk, not reproduced by this audit; tests should prove single final event). |
| UX-001 | P2 | `core/config.py:19-25`; `ui/app.py:86,281` | System prompt says "text chat only: you cannot open applications..." and empty hint says "Text chat only..."; window title still says "Phase 2.1". Misleading in Agent Preview mode. |
| DOC-001 | P2 | `README.md:8-24`; `docs/PHASE_STATUS.md:3-14,199-205` | README status block still says Phase 2.2 complete / 121-case; PHASE_STATUS top is current but older sections still say "Phase 2 NOT started". |
| LINT-001 | P3 | `scripts/phase0_*.py`, etc. | 36 historical ruff findings (e.g. line lengths, S310 URL open); preserve historical evidence scripts rather than rewrite blindly. |

## Strengths

- Clean separation between model output, deterministic validation, policy approvals and simulation;
  no model call receives executors or shell/file handles.
- Strong test volume (903) including 50 security test functions, concurrency tests, resource preflight
  tests, privacy tests and automated Tk UI tests.
- No placeholders presented as real OS functionality; future packages are empty.

## Verdict

Architecture is appropriate for the scope and should be extended, not rewritten. Code-quality status:
**PARTIAL** because four verified semantic/safety gaps and several lifecycle/doc defects remain, while
lint/format/tests are green for `src` and `tests`.
