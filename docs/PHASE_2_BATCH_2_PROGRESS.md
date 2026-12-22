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
