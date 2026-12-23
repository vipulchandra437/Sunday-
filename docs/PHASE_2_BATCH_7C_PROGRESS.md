# PHASE 2 BATCH 7C - PROGRESS CHECKPOINT

| Field | Value |
|---|---|
| Batch | 7C static resource preflight (files, browser; notes already existed) |
| Status | **PARTIAL** |
| HEAD at start | `61ccfef` |
| Suite | 846 collected, **844 passed, 2 failed** |
| Production change (uncommitted) | `src/sunday/core/task_manager.py::_preflight_resources` |
| Recovery snapshot | **Not created in this pass** (context limit). The latest verified snapshot is `snapshots/phase2_batch1_prechange_20261222/`; it predates Batches 7A-7C, so it must not be described as a pre-7C snapshot. |

## Implemented

`_preflight_resources(plan)` now checks, without mutating `SimulationState`:

- **Notes** (unchanged): exact, unique case-insensitive, ambiguous rejected.
- **Files:** `file.read`, `file.trash`, `file.rename`, `file.move` require the source path to exist; `file.create` makes the path available; rename/move update the available set for later steps (create-then-read and rename-then-read work).
- **Browser:** `browser.read`/`browser.summarize` with an explicit string `tab_id` require the tab; `browser.open`/`browser.search` mark that a tab will exist; `$ref` arguments are deferred to the existing runtime validation.

The check runs before approval and before any executor call.

## The two failing tests (confirmed cause)

`test_partial_failure_skips_dependents` (`tests/unit/test_task_manager.py`) and
`test_failed_step_is_not_retried_and_independent_steps_continue`
(`tests/unit/test_phase2_1_milestones.py`) inject a runtime failure by reading a missing file.
That failure is now statically detectable, so the task ends FAILED before execution instead of
PARTIAL. They must be migrated to a controlled failure at the execution boundary (e.g. a
test-only wrapper around `manager._executor.execute` that returns a `SIMULATED_FAILURE` for one
step of an otherwise valid plan) while keeping their original assertions
(PARTIAL, VERIFIED/FAILED/SKIPPED, no retry).

## Not done

- The two test migrations.
- The permanent preflight regressions (missing file with app open, missing source for
  rename/move/trash, create-then-read, rename-then-read, explicit nonexistent tab,
  open-then-read dependency, unrelated tab id, typed `$ref`).
- `docs/PHASE_2_BATCH_7C_REPORT.md` and the STATUS/SECURITY/TEST_MATRIX updates.
- Three consecutive full runs.

## Next exact action

Migrate the two tests with a test-only executor failure injection, add the eight preflight
regressions, then run the full suite three times before documenting.
