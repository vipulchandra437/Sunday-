# SUNDAY Audit V2 - Progress Checkpoint

Project: SUNDAY, `D:\Project Work\sunday` (verified: `pyproject.toml` name `sunday`, `src/sunday/`).
Branch `main`. This audit is read-only; only this directory is written.

## Verified state at checkpoint (2026-12-22 21:58)

| Check | Result |
|---|---|
| `pip check` | no broken requirements |
| `ruff check src tests` | 1 finding: B017 in `tests/unit/test_batch2_deadline_expiry.py:103` |
| `ruff format --check src tests` | 96 files formatted |
| `pytest -q` | **762 collected, 760 passed, 2 failed, 0 errors, 0 skipped** |
| Failing tests | `test_batch2_deadline_expiry.py::test_task_expires_while_provider_is_blocked`, `::test_late_response_cannot_revive_and_next_request_works` |

## Carried evidence from Audit V1 (`docs/audit/20261222_1520/`, 19 reports)

V1 is complete and authoritative for: inventory, phase matrix, capability matrix, security
findings, AI evaluation, failure root causes, code quality, test coverage, performance, UI/UX,
the issue registry, correction batches, closure requirements and the future roadmap.

Issue registry totals (V1, reconciled): **20 issues - P0 3, P1 5, P2 9, P3 3**; 19 confirmed,
1 suspected (EVAL-001).

## Milestone status for V2

| Group | Milestones | Status |
|---|---|---|
| A | M0-M2 inventory, phases, capabilities | NOT_STARTED (V1 evidence reusable) |
| B | M3-M5 architecture, security, lifecycle | PARTIAL - lifecycle evidence captured below |
| C | M6-M9 AI, evaluation integrity, failures, multilingual | NOT_STARTED (V1 evidence reusable) |
| D | M10-M13 testing, performance, UI, hygiene | NOT_STARTED (the test run above is done) |
| E | M14-M17 issues, remaining work, roadmap | NOT_STARTED (V1 registry reconciled) |
| F | M18 deliverables and final validation | PARTIAL - only this checkpoint exists |

## Verified findings so far

- **Watchdog (M5):** both failing tests are test-side defects, not production behaviour:
  1. the event loop in the first test breaks on `queue.Empty` (it should continue), so it never
     sees the final EXPIRED event;
  2. the second test submits a follow-up request while the previous worker may still be exiting
     (a worker-exit race), so the new task stays `IDLE`;
  3. ruff B017: `pytest.raises(Exception)` should be a specific exception.
  The runtime deadline separation (`_on_deadline(task)`, terminal-state guards) is implemented
  but not yet proven by a green test.
- **EVAL-001 (narrowed, unresolved):** the evaluator hashes the dataset file's raw UTF-8 bytes
  (`load_dataset`), so the recorded `194945a1...` versus the on-disk `bae4f70e...` implies
  different file contents, not a different hashing method. The historical result files
  (`%LOCALAPPDATA%\SUNDAY\eval\phase2_final_independent_v1\e2e.json` and `D:\e2e.json`) share the
  same dataset identity and model but have different file SHA-256 values (two saved copies).
- **No production source was modified by this audit.**

## Continuation instructions

Resume in this directory, never restarting completed work:

1. Read this file, then `docs/audit/20261222_1520/19_FINAL_AUDIT_REPORT.md` for carried findings.
2. Group A: write `02_PROJECT_INVENTORY.md` and `03_PHASE_STATUS_MATRIX.md` from V1 plus a
   targeted tree check.
3. Group B: write `07_TASK_LIFECYCLE_AND_TIMEOUTS.md` with the diagnosis above and exact fixes.
4. Group C: `08`, `09`, `10`, `11` from V1 evidence plus `r9_120.json` extraction.
5. Group D: `12` with the run above; `13`, `14`, `15` from V1.
6. Group E: `16`/`17` reconciled registry, `18`, `19`, `20`.
7. Group F: `21`, `22`, `23`, then final validation (all files exist, registry totals agree).
8. Do not modify source, tests, datasets or historical evidence; do not run live inference.

## Next safe action

Write `07_TASK_LIFECYCLE_AND_TIMEOUTS.md` and fix the two test-side defects in a later
*implementation* task (not this audit).
