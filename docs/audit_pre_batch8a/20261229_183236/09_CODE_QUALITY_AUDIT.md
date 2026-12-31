# Code Quality Audit

## Structure and hygiene (`VERIFIED`)

- Layered layout under `src/sunday/`: `brain/`, `core/`, `services/`, `tools/`, `ui/`, plus
  empty future packages `platform_win/`, `voice/`, `memory/` (only `__init__.py`).
- 42 production Python files, 8,601 lines; Pydantic v2 boundaries; type hints and
  `from __future__ import annotations`; internal import graph clean in prior review; all
  production files valid UTF-8 including Hindi/Devanagari literals.
- 65 test Python files, 598 test functions; 938 collected test cases.
- Largest files (maintainability risk): `task_manager.py` 1,172 lines, `semantic_validator.py`
  1,039, `intent.py` 1,033, `ui/app.py` 651, `planner.py` 498, `schemas.py` 489. Regex
  density in intent/semantic validator is the main comprehension risk; extend rather than
  rewrite.
- No forbidden execution mechanisms: `rg` scan found no `subprocess`, `os.system`,
  `shell=True`, `Popen`, PowerShell/cmd, registry/winreg or elevation calls in `src`
  (`src_risky_scan.txt`). No network calls or file writes in simulated tools
  (`src_network_persist_scan.txt`); `LOCALAPPDATA` references are confined to evaluation/
  runtime boundaries as designed.

## Lint, format, dependencies (`VERIFIED`)

| Check | Result |
|---|---|
| `pip check` | Exit 0, "No broken requirements found." |
| `ruff check src tests` | Exit 0, "All checks passed!" |
| `ruff format --check src tests` | Exit 0, 107 files already formatted |
| `ruff check scripts` | Exit 1, 36 historical Phase 0 findings (LINT-001) |
| `pytest -q -m "not live"` | 938 passed, 0 failed/errors/skipped (JUnit 31.920 s) |

`pyproject.toml` retains `--capture=no` Tk workaround (TEST-001) and excludes `live` marker
by default.

## Working-tree diff review (`VERIFIED` scope)

- Existing uncommitted changes cover Batch 7C (resource preflight, executor/schemas/
  task_manager/mock_files, evaluator), Batch 7D (concurrency/unknown outcome, operation
  families, persisted evaluation privacy), and Batch 8A (semantic browser dependency).
- Snapshot comparison against `snapshots/phase2_batch8a_prechange_20261228/`: changed
  `src/sunday/core/semantic_validator.py`, `tests/unit/test_semantic.py`,
  `tests/unit/test_batch7c_resource_preflight.py`; new
  `tests/security/test_batch8a_browser_dependency.py`; prior V3 audit files also postdate
  snapshot. No unexplained source drift.
- Current working tree passes all 938 tests and ruff; changes are isolated to semantic
  dependency validation plus existing Batch 7C/7D work.
- Audit did not modify any production source or test. Only files under
  `docs/audit_pre_batch8a/20261229_183236/` were written.

## Code debt observations

- `approval.py`: `_states` never pruned; `wait_for_decision` uses raw `time.monotonic`
  instead of injected clock (LIFE-002).
- `task_manager.py`: terminal safety-net assignment and potential timer/worker finish race
  remain static debt; Batch 7D added terminal guard and concurrency tests (LIFE-003, race
  not reproduced).
- `semantic_validator.py`: wildcard `"*"` shortcut (line 445), missing `file.list` in
  `_TARGET_ARGS` (lines 294-308), files-before-notes `_request_family` (lines 772-780),
  request-echo generic title acceptance.
- `services/audit.py` / `task_manager.py`: activity capability includes raw path/URL; module
  docstring claims no private content (SEC-006).
- `core/config.py` lines 20-22 and `ui/app.py` lines 1, 86, 232, 281, 466 carry stale
  "chat only"/Phase 1/Phase 2.1 copy (UX-001).
- Docs: top-level `PHASE_STATUS.md` still "Current phase: Phase 2.2" and old counts;
  `README.md` leads with Phase 2.2/2.3; referenced docs `docs/DASHBOARD.md`,
  `docs/SUNDAY_Audit_and_Build_Plan.md`, `docs/SUNDAY_Phase_1_Master_Prompt.md`,
  `docs/notes.md` are absent (DOC-001).
- Historical incomplete audit `docs/audit_v2/20261222_2158/` contains only
  `00_AUDIT_PROGRESS.md`; prior V3 audit is preserved as input-only history.
