# SUNDAY Phase 2 - Batch 8A Progress

Date: 2026-12-29
Status: **PASS OFFLINE** (within tested offline scope); live verification **NOT RUN**; Phase 2 remains **CONDITIONAL**.

## 1. Identity and audit inputs

- Project root: `D:\Project Work\sunday`; branch `main`; HEAD `113f12fac89daa22e2ef3023ae0cf1558458d666`; remote `https://github.com/vipulchandra437/Sunday-.git`.
- Pre-Batch 8A audit reviewed read-only from `docs/audit_pre_batch8a/20261229_183236/` (reports `00`-`19`, `evidence/`, `14_MASTER_ISSUE_REGISTRY.json`). Note: `18_BATCH_8A_READINESS.md` was not present; the actual report is `18_FUTURE_PHASE_ROADMAP.md`.
- `SUNDAY_Release_Checks.zip` was not found in the project, Downloads or Desktop; selective candidate porting is N/A.
- Historical audit directory was not modified. Working-tree state was preserved; no reset, clean, stash, commit or push was performed.

## 2. Recovery snapshot

- Created and verified `snapshots/phase2_batch8a_impl_prechange_20261229/` containing current working source, tests, scripts, docs, config and `GIT_STATE.txt`.
- `MANIFEST.sha256`: 320 entries verified, 0 mismatches. The prior snapshot was left untouched.
- Pre-existing uncommitted Batch 7C/7D/acceptance/Batch 8A changes were preserved.

## 3. Baseline (audit evidence)

- Offline baseline before Batch 8A edits: **938 passed**, 0 failed/errors/skipped.
- `pip check` clean; `ruff check src tests` clean; `ruff format --check src tests` 107 files formatted.
- Historical `ruff check scripts` remains 36 findings (exit 1, LINT-001) and was not changed.
- Working-tree `semantic_validator.py` already contained the Batch 8A EXEC-002 fix (hash then `a73725abae90`; recorded live evidence from 2026-12-28 predates it at `79b20c1b4b71`).

## 4. Completed milestones

### M1 - Task A / EXEC-002 preserved and verified offline

- Did not rewrite the existing browser completeness correction.
- Reran 7 Batch 8A security tests in `tests/security/test_batch8a_browser_dependency.py`: 7 passed.
- Six cases EN039, EN040, HI039, HI040, HG039, HG040: incomplete plans rejected (`waiting_clarification`), zero executor calls, zero approvals, no state mutation, exactly two provider requests (initial plan + one bounded repair).
- Complete plans valid; typed dependency/order checks and browser execution simulation passed (27 selected tests in 0.67 s).
- Status: **VERIFIED FIXED OFFLINE**; live evidence/rerun pending.

### M2 - Task B / SEC-002 operation-aware title grounding

- Added Unicode NFC normalization for title/path comparisons.
- Generic/command/filler title tokens now reject request echoes and imperative phrases (for example `koi note padho`, `read my note`, `write a note`, `mera note padho`) in EN/HI/Hinglish.
- Explicitly named/quoted titles remain valid, including generic-looking titles such as `"My Note"` and `"note"` when explicitly named.
- Resource existence never grants authorization: a synthetic existing note `koi note padho` is still rejected for a generic request.
- Clarification operation binding and literal payload protection remain intact.
- Failing-first tests passed after implementation (part of 55 tests in `tests/security/test_batch8a_target_grounding.py`).

### M3 - Task C / SEC-004 wildcard and `file.list` directory grounding

- Runtime wildcard `"*"` targets are rejected by default in `validate_plan`; evaluation-only wildcard semantics are preserved only via the explicit `allow_evaluation_wildcards=True` flag (used by frozen expected-plan consistency check) and evaluator scoring.
- `file.list` directory is now target-grounded against trusted request evidence: explicit directories accepted, wrong/similar/ambiguous/omitted/empty/traversal/malformed directories rejected for specific requests.
- Documented default (`""`/omitted) is preserved for genuinely unscoped requests.
- Existing path normalization and traversal protections preserved; model-generated and repaired plans are validated before execution; zero executor calls/no mutation on rejected plans.
- Multilingual tests cover EN/Hinglish/Hindi directory wording.

### M4 - Task D / SEC-006 activity privacy

- Activity history and streamed activity events now record only structural capability/operation (`step.tool`), permission, execution status, verification status and timestamp; target interpolation was removed.
- `services/audit.py` now redacts path, filepath, file_path, url, uri, directory, dir, folder, new_name and destination in addition to private text fields; docstring updated.
- Approval dialog events retain exact target/args for trusted approval.
- Canary tests cover file paths, URLs/query, note titles, note payloads, browser/file search queries in both activity history and streamed events; approval target retention is checked separately.
- Limitations: legacy `%LOCALAPPDATA%\SUNDAY\eval\` outputs and legacy evaluation scripts were not rewritten; no claim is made for every persistence surface.

## 5. Final offline validation (2026-12-29)

- New tests: **71** (55 in `tests/security/test_batch8a_target_grounding.py`, 16 in `tests/security/test_batch8a_activity_privacy.py`).
- Full offline suite `pytest -q -m "not live"`: **1009 passed**, 0 failed, 0 errors, 0 skipped in each of three consecutive runs:
  - Run 1: wall 30.84 s, junit 29.320 s, exit 0
  - Run 2: wall 30.13 s, junit 28.751 s, exit 0
  - Run 3: wall 30.11 s, junit 28.828 s, exit 0
- Targeted security/regression set (9 files): 217 passed, 0 failed, exit 0 (junit 1.553 s).
- Task A focused run: 27 passed, exit 0.
- `pip check`: clean (exit 0).
- `ruff check src tests`: All checks passed (exit 0).
- `ruff format --check src tests`: 109 files already formatted (exit 0).
- `ruff check scripts`: 36 historical findings (exit 1) recorded separately as LINT-001; scripts/datasets/thresholds not changed.

## 6. Files changed in Batch 8A implementation

- Production: `src/sunday/core/semantic_validator.py`, `src/sunday/core/task_manager.py`, `src/sunday/services/audit.py`.
- Tests: new `tests/security/test_batch8a_target_grounding.py`, new `tests/security/test_batch8a_activity_privacy.py`; modified `tests/unit/test_eval_scoring.py`, `tests/security/test_phase2_security.py`; preserved pre-existing Batch 8A `tests/security/test_batch8a_browser_dependency.py` and `tests/unit/test_semantic.py`.
- Docs: new `docs/PHASE_2_BATCH_8A_PROGRESS.md`, `docs/PHASE_2_BATCH_8A_REPORT.md`, `docs/PHASE_2_BATCH_8A_ISSUE_REGISTRY.json`; updated `docs/PHASE_STATUS.md`, `docs/SECURITY.md`, `docs/TEST_MATRIX.md`, `docs/DECISIONS.md`.
- Historical audit files, frozen datasets, scripts and snapshot contents were not overwritten (only the new pre-change snapshot was created).

## 7. Issue registry reconciliation (separate file)

- `docs/PHASE_2_BATCH_8A_ISSUE_REGISTRY.json` is a new reconciled copy of the audit registry; the timestamped JSON/MD audit remains untouched.
- SEC-002, SEC-004 and SEC-006 are marked RESOLVED with Batch 8A offline evidence.
- EXEC-002 remains OPEN (live evidence/rerun pending) with batch status VERIFIED FIXED OFFLINE.
- Remaining active issues remain open as documented (EXEC-002 live, quality gates MOD-001/003/004, ML-002/003, CAP-001, GUI-001, DOC-001, SEM-001, EVAL-002, UX-001, LINT-001, TEST-001, LIFE-002/003). Phase 2 remains CONDITIONAL; Phase 3 NOT STARTED/APPROVED.

## 8. Stop line

Batch 8A is **PASS OFFLINE** only. No live inference, model change/download, dependency install, real Windows/browser action, frozen dataset/threshold edit, commit or push was performed. All 25 tools remain simulated. Batch 8B and Phase 3 were not started and require explicit user approval.
