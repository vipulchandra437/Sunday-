# PHASE 2 BATCH 7C - PROGRESS CHECKPOINT

| Field | Value |
|---|---|
| Batch | 7C static resource preflight (files, browser; notes already existed) |
| Status | **PASS OFFLINE within the tested scope** - completed |
| HEAD at start | `113f12f` (includes the 7C preflight from the earlier session) |
| Baseline | 846 collected, 846 passed at session start (the stale 844/2 report predates `113f12f`) |
| Recovery snapshot | `snapshots/phase2_batch7c_prechange_20261227/` created in this session; 233 files, `MANIFEST.sha256` recomputed and matched |
| Original pre-change snapshot | **Not created** in the earlier 7C session before its preflight edit; disclosed above. `snapshots/phase2_batch1_prechange_20261222/` predates Batches 7A-7C and is not a pre-7C snapshot. |
| Master audit | `SUNDAY_Audit_and_Build_Plan.md` is **not available locally** |

## Mandatory reviews

Read: `AGENTS.md`, `docs/PHASE_STATUS.md`, `docs/SECURITY.md`, `docs/TEST_MATRIX.md`,
`docs/PHASE_2_BATCH_7B_REPORT.md`, the prior `docs/PHASE_2_BATCH_7C_PROGRESS.md`.

## Runtime-failure test fixtures (step 3)

Already migrated at `113f12f`; re-verified in this session (2 passed):

- `tests/unit/test_task_manager.py::test_partial_failure_skips_dependents`
- `tests/unit/test_phase2_1_milestones.py::test_failed_step_is_not_retried_and_independent_steps_continue`

Both read the existing `docs/readme.txt`; a test-only `file.read` spec built with
`dataclasses.replace` raises `ValueError("Injected runtime failure")`, which the real
`SimulatedExecutor` converts to `SIMULATED_FAILURE`. Original PARTIAL / VERIFIED / FAILED /
SKIPPED assertions remain; the failure is asserted to be attempted exactly once.

## Failing-first evidence (new file `tests/unit/test_batch7c_resource_preflight.py`)

First run before any production fix: **4 failed** (plus passing existing cases):

1. `test_rename_destination_collision_rejected_before_approval_or_execution` - the plan
   reached approval and executed `file.rename`, then failed at runtime.
2. `test_move_destination_collision_rejected_before_approval_or_execution` - same.
3. `test_trash_then_read_removed_file_rejected_before_approval_or_execution` - approval
   was requested and `file.trash` + `file.read` executed; final state PARTIAL instead of
   being rejected statically.
4. `test_preflight_does_not_mutate_simulation_state` - the invalid trash-then-read plan was
   not rejected (`_preflight_resources` returned `None`).

Browser identity cases (`tab1` after `browser.open`, unrelated `tab9`) were already rejected
by the existing preflight; the placeholder `tabs.add("<new>")` was dead and is removed.

## Corrections implemented

- `src/sunday/tools/mock_files.py`: extracted `rename_target(path, new_name)` and
  `move_target(path, destination)`; `_rename`/`_verify_rename`/`_move`/`_verify_move` now use
  them so preflight and execution share one destination calculation.
- `src/sunday/core/task_manager.py::_preflight_resources`:
  - **Trash projection:** `file.trash` removes the path from the projected inventory, so a
    later read/rename/move of the removed path is rejected before approval or execution.
  - **Destination conflicts:** rename/move reject an existing target using the shared
    helpers, matching `mock_files` runtime rules; no approval is requested for the invalid plan.
  - **Path normalization:** file source paths and move destinations are normalized with
    `normalize_virtual_path` during preflight (same rule as execution); state is never mutated.
  - **Browser identity:** removed `tabs.add("<new>")`. Explicit `tab_id` must already exist
    in the initial simulated tabs. `browser.open`/`browser.search` never register a guessed
    id; a typed `$ref` dependency resolves the generated id at execution.
- Migrated runtime-failure fixtures unchanged.

## Targeted verification after the correction

`tests/unit/test_batch7c_resource_preflight.py` (20 tests), existing note preflight
(`test_batch1_preexecution_validation.py`), `test_task_manager.py`,
`test_phase2_1_milestones.py`, `test_planner.py`, `test_simulation.py`: all passed; ruff clean.

Security/dependency targeted run: **137 passed**, 0 failed, 0 skipped (`tests/security`,
`test_policy_approval.py`, `test_batch1_preexecution_validation.py`,
`test_batch7c_resource_preflight.py`).

## Full validation

- First complete suite after corrections: **866 passed**, 0 failed, 0 errors, 0 skipped
  (29.905 s). New test file contributes 20 tests over the 846 baseline.
- `pip check`: clean. `ruff check src tests`: clean. `ruff format --check src tests`: clean
  (103 files).
- Three consecutive complete runs: **866 passed**, 0 failed, 0 errors, 0 skipped in each
  (28.240 s, 27.706 s, 27.270 s; all exit 0).
- `docs/PHASE_2_BATCH_7C_REPORT.md` created; `docs/PHASE_STATUS.md`, `docs/SECURITY.md` and
  `docs/TEST_MATRIX.md` updated.

## Final state

Batch 7C is **PASS OFFLINE within the tested scope**. Local changes remain uncommitted; no
commit or push was performed. Batch 7D and Phase 3 have NOT been started.

## Open limitations (unchanged)

- Preflight is static availability checking, not a rollback or transactional guarantee.
- Runtime-only failures (injected tool errors, timeouts) are reported truthfully and never
  retried; completed steps remain recorded.
- Browser tab ids generated at runtime are validated through the typed `$ref` mechanism.
- In-flight concurrency verification, residual evaluation-preview privacy risk, live AI
  acceptance and manual GUI verification remain open.
