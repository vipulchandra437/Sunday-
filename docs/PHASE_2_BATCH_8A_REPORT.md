# SUNDAY Phase 2 - Batch 8A Implementation Report

Date: 2026-12-29
Final verdict: **PASS OFFLINE** (within tested offline scope); Phase 2 remains **CONDITIONAL**.

## 1. Identity, audit inputs and recovery

- Identity: project `D:\Project Work\sunday`, branch `main`, HEAD `113f12fac89daa22e2ef3023ae0cf1558458d666`, remote `https://github.com/vipulchandra437/Sunday-.git`, dirty working tree preserved.
- Audit reviewed read-only: `docs/audit_pre_batch8a/20261229_183236/` reports `00`-`19`, `evidence/` and `14_MASTER_ISSUE_REGISTRY.json`. `18_BATCH_8A_READINESS.md` was absent; actual file is `18_FUTURE_PHASE_ROADMAP.md`.
- `SUNDAY_Release_Checks.zip` was absent from project, Downloads and Desktop; no candidate files were ported.
- Recovery snapshot: `snapshots/phase2_batch8a_impl_prechange_20261229/` (source, tests, scripts, docs, config, `GIT_STATE.txt`, `MANIFEST.sha256`); 320 manifest entries verified, 0 mismatches; prior snapshot untouched.
- Baseline before edits: **938 passed** offline, 0 failed/errors/skipped; `pip check` clean; `ruff check src tests` clean; `ruff format --check src tests` 107 files; historical `ruff check scripts` 36 findings.

## 2. Task A - EXEC-002 (preserved offline correction)

- Existing browser completeness correction was not rewritten.
- Reran 7 Batch 8A security tests (`tests/security/test_batch8a_browser_dependency.py`): 7 passed.
- Six cases EN039, EN040, HI039, HI040, HG039, HG040: incomplete plans reject with `WAITING_CLARIFICATION` / "missing a requested action: browser read/summarize", zero executor calls, zero approvals, no state mutation, two provider requests (initial plan + one bounded repair), no step verified.
- Complete plans remain valid; typed `$ref` dependencies, required ordering, wrong-tool/reversed-order rejection and simulated browser execution verification passed in focused run (27 passed, exit 0, 0.67 s).
- Marked **VERIFIED FIXED OFFLINE**; live evidence/rerun pending.

## 3. Task B - SEC-002 (operation-aware note title grounding)

- `semantic_validator.py` uses NFC normalization and shared normalized target matching.
- Generic, filler and imperative/command tokens reject request echoes and command-derived invented titles across EN/HI/Hinglish (`koi note padho`, `mera note padho`, `read my note`, `write a note`, Devanagari equivalents).
- Explicit naming forms (`titled`, `named`, `called`, quoted or unquoted) remain valid, including generic-looking titles `"My Note"` and `"note"` when explicitly named.
- Resource existence never authorizes a generic request: existing synthetic note `koi note padho` still rejected for `"Mera koi note padho."`; pipeline stops at clarification with zero calls/approvals/no mutation.
- Clarification operation binding and literal payload protection preserved; no hardcoded evaluation sentences in production logic.
- Failing-first tests were written and observed failing before implementation, then passed.

## 4. Task C - SEC-004 (wildcard and `file.list` directory)

- Runtime wildcard `"*"` is rejected by default in `validate_plan`. Evaluation-only wildcard behavior remains available only with explicit `allow_evaluation_wildcards=True` (frozen expected-plan consistency check) and evaluator scoring; frozen datasets unchanged.
- `file.list` directory is validated against trusted request evidence: explicit requested directory must match exactly (normalized), wrong/similar/ambiguous/omitted/empty/traversal/malformed values are rejected.
- Genuinely unscoped requests retain the documented default (`""` or omitted).
- Path normalization/traversal protections preserved; model-generated and repaired plans validated before execution; rejected pipelines have zero executor calls, zero approvals, no state mutation.
- Multilingual EN/Hinglish/Hindi tests passed.

## 5. Task D - SEC-006 (activity privacy)

- `task_manager._simulate` activity records now use operation-only capability (`step.tool`), not interpolated target values; streamed activity events are structural (operation, permission, execution status, verification status, timestamp).
- `services/audit.py` redacts `path`, `filepath`, `file_path`, `url`, `uri`, `directory`, `dir`, `folder`, `new_name` and `destination` alongside private text fields; docstring aligned.
- Trusted approval dialog/event retains exact target and arguments.
- Canary tests cover file paths, URLs/query, note titles, note payloads, browser/file search queries in activity history and streamed events, and verify approval target retention.
- Scope limitation: not all persistence surfaces are claimed; legacy `%LOCALAPPDATA%\SUNDAY\eval\` outputs and legacy evaluation scripts remain untouched as documented in Batch 7D.

## 6. Executor call counts and multilingual verification

- Rejected workflows (SEC-002 echo/generic title, existing synthetic note, runtime wildcard, wrong/similar/ambiguous/omitted/traversal `file.list` directory, repaired invalid plan, incomplete browser plans): **zero executor calls, zero approvals, no `SimulationState` mutation**.
- Valid workflows (explicit named title, valid `file.list` directory, unscoped `file.list` default, valid repaired plan, complete dependent browser plan): exact single expected executor call and independent verification passed.
- Multilingual verification covered EN, Hindi and Hinglish titles, directory requests and six browser dependency cases (EN039/040, HI039/040, HG039/040).

## 7. Existing functionality preserved

- 938 pre-existing tests remained passing; only legitimate new tests added (71).
- Prior combined protections preserved: clarification binding, literal payload protection, multiplicity/repetition, static resource preflight, approval binding/single-use, cancellation/deadline, no real OS/network tools.
- Only legacy expectation changed: `tests/security/test_phase2_security.py::test_redaction_hides_private_free_text` now expects paths redacted; `tests/unit/test_eval_scoring.py` passes the evaluation-only wildcard flag for frozen expected-plan notation.

## 8. New regression tests

- `tests/security/test_batch8a_target_grounding.py`: 55 tests (SEC-002 and SEC-004, semantic and pipeline with real task manager/scripted providers/simulated executor).
- `tests/security/test_batch8a_activity_privacy.py`: 16 tests (SEC-006 canaries and redaction fields).
- Total new tests: 71; failing-first evidence recorded before production edits.

## 9. Three consecutive full offline runs

Command: `pytest -q -m "not live"` (Windows `.venv`, Python 3.12.10).

| Run | Result | Failed | Errors | Skipped | Wall | JUnit time | Exit |
|---|---|---|---|---|---|---|---|
| 1 | 1009 passed | 0 | 0 | 0 | 30.84 s | 29.320 s | 0 |
| 2 | 1009 passed | 0 | 0 | 0 | 30.13 s | 28.751 s | 0 |
| 3 | 1009 passed | 0 | 0 | 0 | 30.11 s | 28.828 s | 0 |

Targeted security/regression set (9 files): 217 passed, 0 failed, exit 0 (junit 1.553 s).

## 10. Dependency, lint and format checks

- `pip check`: "No broken requirements found." exit 0.
- `ruff check src tests`: All checks passed, exit 0.
- `ruff format --check src tests`: 109 files already formatted, exit 0.
- `ruff check scripts`: historical **36 findings**, exit 1 (LINT-001) recorded separately; no scripts/datasets/thresholds edited.

## 11. Files changed

- Production: `src/sunday/core/semantic_validator.py`, `src/sunday/core/task_manager.py`, `src/sunday/services/audit.py`.
- Tests: `tests/security/test_batch8a_target_grounding.py` (new), `tests/security/test_batch8a_activity_privacy.py` (new), `tests/unit/test_eval_scoring.py`, `tests/security/test_phase2_security.py`; pre-existing `tests/security/test_batch8a_browser_dependency.py` and `tests/unit/test_semantic.py` preserved.
- Docs: `docs/PHASE_2_BATCH_8A_PROGRESS.md` (new), `docs/PHASE_2_BATCH_8A_REPORT.md` (new), `docs/PHASE_2_BATCH_8A_ISSUE_REGISTRY.json` (new reconciled copy), updated `docs/PHASE_STATUS.md`, `docs/SECURITY.md`, `docs/TEST_MATRIX.md`, `docs/DECISIONS.md`.
- Pre-existing uncommitted Batch 7C/7D/acceptance/docs/audit files were preserved.

## 12. Documentation and issue registry

- Updated progress/report/status/security/test matrix/decisions as listed.
- New `docs/PHASE_2_BATCH_8A_ISSUE_REGISTRY.json` reconciles the audit registry without overwriting `docs/audit_pre_batch8a/20261229_183236/`; SEC-002/SEC-004/SEC-006 marked RESOLVED (offline verified), EXEC-002 remains OPEN with batch status VERIFIED FIXED OFFLINE (live pending), remaining active issues retained and Phase 2 remains CONDITIONAL.

## 13. Remaining defects and open items

- EXEC-002 live evidence/rerun pending; recorded 2026-12-28 live violations predate fix.
- Phase 2 quality gates remain failing/unsatisfied per final acceptance: MOD-001/003/004, ML-002/003, CAP-001, SEM-001, EVAL-002 (no fresh hold-out), GUI-001 (manual 20-step NOT RUN/BLOCKED), DOC-001, UX-001.
- LINT-001 (36 historical script findings) and TEST-001 (`--capture=no` pytest workaround) remain open P3.
- LIFE-002/LIFE-003 lifecycle debt remains open.
- SEC-006 does not claim every persistence surface; historical eval outputs/evaluator scripts unchanged.
- Live planner evaluation, model changes/downloads, dependency installs, real Windows/Brave automation, Phase 3, Batch 8B were NOT run/implemented.

## 14. Final verdict and Batch 8B readiness

- **PASS OFFLINE** for Batch 8A scope (four tasks tested, rejected workflows zero executor calls, valid workflows verified, three full offline runs 1009 passed, checks clean, docs updated).
- Phase 2 remains **CONDITIONAL**; Phase 3 **NOT STARTED/NOT APPROVED**; all 25 tools simulated.
- Batch 8B: not started and requires explicit user approval; remaining blockers and readiness conditions are listed above (live acceptance/EXEC-002 live close, quality gates, fresh hold-out, manual GUI).
- Git: **no commit, no push**, working tree uncommitted changes preserved.
