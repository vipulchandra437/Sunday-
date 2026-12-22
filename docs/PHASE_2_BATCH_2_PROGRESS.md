# PHASE 2 BATCH 2 - PROGRESS CHECKPOINT

| Field | Value |
|---|---|
| Baseline entering Batch 2 | 739 tests (Batch 1, three consecutive runs) |
| After ARG-001 main correction | **749 tests**, 0 failed; ruff and `pip check` clean |
| Current | Fixing the missing-note-title clarification (ARG-001 follow-up) |
| Batch 1 | SEC-001/002/003 + EXEC-001 PASS offline within their declared scopes |

## Completed

- ARG-001 core: `_clean_title()` in `src/sunday/core/intent.py` removes naming markers
  (`titled`, `named`, `called`, `with the title`, `naam ka/ki`, `नाम का/की`) and keeps quoted
  titles verbatim. EN007 now completes with two verified steps.
- New tests: `tests/unit/test_batch2_argument_extraction.py`.

## In progress

- Missing title after a marker (`Read the note titled.`) must ask which note, with zero
  executor invocations and no empty-title tool operation.

## Remaining limitations

- Single-clause note reads (e.g. `Read the note named Ideas.`) still route to the planner.
- Compound clarification follow-ups remain limited.

## Next exact action

Finish the missing-title clarification, run the full suite, update this file.

## CLAIM-001 (2026-12-22)

- PASS offline: an action request whose planner outcome is chat no longer shows the model text as a completed action; it asks for clarification with a trusted message.
- src/sunday/core/task_manager.py; new tests/security/test_batch2_completion_claims.py (9 tests).
- Full suite: 758 passed, 0 failed.


## LIFE-001 (2026-12-22)

- PASS offline: task manager records a terminal EXPIRED state when the planning deadline has passed; the evaluator persists timed_out and cancels the task; the lifecycle tests synchronize on cancellation.
- Full suite: 760 passed, 0 failed; pip and ruff clean.
- Remaining limitation: a provider that ignores cancellation still holds its worker until its HTTP timeout (no overlapping inference is started).


## Batch 2D closure (2026-12-22)

- ARG-001 completed offline (naming markers, quoted titles, missing-title clarification).
- CLAIM-001 completed within action-request scope (no unverified success claims; simulation labelled).
- LIFE-007 watchdog correction implemented: the timer is task-bound, expires the visible task at the deadline, and late replies cannot revive it.
- Both watchdog regression tests pass; ruff B017 resolved.
- Baseline: **762 passed**, 0 failed, 0 skipped, three consecutive runs (22.9 s / 23.5 s / 23.3 s).

