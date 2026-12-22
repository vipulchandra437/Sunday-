# PHASE 2 BATCH 1 - PROGRESS CHECKPOINT (final)

| Field | Value |
|---|---|
| Batch | 1 - SEC-001, SEC-002, SEC-003, EXEC-001 |
| Status | **Batch 1D: combined validation in progress** |
| Recovery snapshots | `snapshots/phase2_batch1_prechange_20261222/` (197 files, verified) and the later per-correction snapshots |
| Baseline before Batch 1 | 686 automated tests |
| Current offline | 739 automated tests in one complete run; three consecutive runs recorded in the Batch 1D report |

## Verified milestone history

| Milestone | Result |
|---|---|
| SEC-001 | PASS offline - 703 tests |
| SEC-002 | PASS offline - 724 tests |
| SEC-003 | PASS offline - 733 tests |
| EXEC-001 | static note-availability preflight implemented - 739 tests in one complete offline run |
| Batch 1D | combined validation in progress |

## Implemented corrections

- **SEC-001** (`src/sunday/core/intent.py`): explicit restrictions are recognized
  ("leave/keep X closed", "without opening Y", "only X, not Y", "bina Y khole", Hindi/Hinglish
  equivalents). Restricted targets receive no operation, shared verbs never cross a restriction,
  and restrictions are recorded for independent semantic enforcement.
- **SEC-002** (`src/sunday/core/semantic_validator.py`): token-based generic title detection -
  a title made entirely of articles, possessives, fillers or generic object words is rejected.
  Explicitly named titles remain valid. `tests/security/test_batch1_target_grounding.py` (21).
- **SEC-003** (`tests/unit/test_batch1_preexecution_validation.py`): HG020 and missing-target
  multi-step requests are proven to execute nothing (executor spy).
- **EXEC-001** (`src/sunday/core/task_manager.py`): `_preflight_resources` rejects missing or
  ambiguous simulated notes before approval or execution, while allowing notes created earlier
  in the same plan and deferring `$ref` arguments to runtime.

## Migrations recorded

- `test_partial_failure_skips_dependents` and `test_failed_step_is_not_retried_and_independent_steps_continue`
  moved from a missing-note failure to a missing-file runtime failure, because missing notes are now
  statically preflighted. Their original intent (partial failure, dependent skipping, no retry,
  accurate records) is preserved. Note: a missing file is also statically detectable in principle -
  file preflight is a documented Batch 2/later improvement.

## Remaining limitations

- ARG-001: `titled Meeting` can be captured inside the note title (Batch 2 correction).
- Static resource preflight covers notes only (later Phase 2 improvement).
- Compound clarification follow-ups are limited (later Phase 2 improvement).
- Application restrictions do not yet extend to every tool family (later Phase 2 improvement).
- No live inference after the Batch 1 changes.

## Next exact action

Complete three consecutive full-suite runs, finish the Batch 1 report, then stop - Batch 2 is separate.
