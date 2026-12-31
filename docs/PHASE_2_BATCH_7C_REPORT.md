# PHASE 2 BATCH 7C - REPORT

## Verdict: PASS OFFLINE within the tested scope

Batch 7C completed static resource preflight for the simulated note, file and browser
families, corrected the confirmed file-projection and destination-conflict defects, verified
the runtime-failure fixtures, and added permanent integration regressions. Preflight is
static availability checking only: it is not a rollback or transactional guarantee. Phase 2
remains **CONDITIONAL**; Phase 3 has NOT started.

## 1. Project identity and Git state

- Project root: `D:\Project Work\sunday`; repository `vipulchandra437/Sunday-`; branch `main`.
- HEAD at session start: `113f12f` ("Preflight simulated file and browser resources (7C)");
  working tree clean at session start.
- The task baseline said 846 collected, 844 passed, 2 failed. The actual checked-out HEAD
  `113f12f` already contained the two runtime-failure test migrations and passed 846/846.
  Re-running the two named tests in this session: **2 passed**.
- No commit or push was performed in this session.

## 2. Audit requirements reviewed

Read: `AGENTS.md`, `docs/PHASE_STATUS.md`, `docs/SECURITY.md`, `docs/TEST_MATRIX.md`,
`docs/PHASE_2_BATCH_7B_REPORT.md`, and the prior `docs/PHASE_2_BATCH_7C_PROGRESS.md`.
`SUNDAY_Audit_and_Build_Plan.md` is **not available locally** (disclosed).

Requirement applied: reject incomplete, invalid or unauthorized plans before the first side
effect whenever the problem is statically detectable. Existing layers (task manager, intent /
planner, registry + semantic validation, safety policy, resource preflight, approval,
executor, independent verifier, audit) were preserved; no second execution engine was added.

## 3. Recovery snapshot

- Created `snapshots/phase2_batch7c_prechange_20261227/`: 233 files (root files, `docs/`,
  `scripts/`, `src/`, `tests/`) plus `MANIFEST.sha256`.
- Verification: every copied file's SHA-256 matched its source; recomputing the manifest over
  the snapshot matched entry-for-entry (`manifest_match True`).
- **Disclosure:** the earlier 7C preflight edit (commit `113f12f`) did not have an original
  pre-change snapshot. This snapshot captures the state at `113f12f`, before this session's
  corrections. `snapshots/phase2_batch1_prechange_20261222/` predates Batches 7A-7C and is not
  a pre-7C snapshot.

## 4. Confirmed defects and failing-first evidence

Test file added: `tests/unit/test_batch7c_resource_preflight.py` (20 test cases). Its first
run before any production change produced **4 failures**:

| Failing-first test | Observed before the fix |
|---|---|
| `test_rename_destination_collision_rejected_before_approval_or_execution` | Approval was requested and `file.rename` executed; runtime failure, not a preflight rejection |
| `test_move_destination_collision_rejected_before_approval_or_execution` | Same for `file.move` into an occupied destination |
| `test_trash_then_read_removed_file_rejected_before_approval_or_execution` | Approval requested; `file.trash` and `file.read` both executed; final state `PARTIAL` |
| `test_preflight_does_not_mutate_simulation_state` | The invalid trash-then-read plan returned `None` from `_preflight_resources` instead of being rejected |

Confirmed file preflight defects:

- `file.trash` did not remove the path from the projected file inventory, so a following
  read/rename/move of the removed path passed preflight.
- Rename/move preflight did not check whether the target path already exists, unlike
  `mock_files.py` runtime rules.
- Preflight compared raw paths instead of the normalized virtual path used by execution.

Browser resource identity (source inconsistency confirmed, no exploitable acceptance
reproduced): preflight registered the placeholder `tabs.add("<new>")`. Explicit tab ids are
validated against real ids in `SimulationState` (`tab_id` pattern `^tab[0-9]+$` rejects
`<new>`), so the placeholder authorized nothing; it was dead and misleading. It is removed.
Verification added: an existing tab can be read; a missing explicit tab, a guessed generated
id (`tab1` right after `browser.open`) and an unrelated id (`tab9`) are rejected before any
execution; a valid `browser.open` then typed `$ref` read/summarize executes correctly.

## 5. Runtime-failure fixture migrations

Already migrated at HEAD `113f12f`; re-verified in this session (no production bypass):

- `tests/unit/test_task_manager.py::test_partial_failure_skips_dependents`
- `tests/unit/test_phase2_1_milestones.py::test_failed_step_is_not_retried_and_independent_steps_continue`

Both use the existing synthetic file `docs/readme.txt` in the plan and user request. A
test-only registry built with `dataclasses.replace` replaces only `file.read.execute` with a
callable that raises `ValueError("Injected runtime failure")`; schema, permissions and
verification configuration are preserved. The real `SimulatedExecutor` converts the
`ValueError` to `SIMULATED_FAILURE`. Semantic validation, policy, preflight, approval and
execution remain real.

Preserved assertions: Test 1 - `PARTIAL`, statuses `[VERIFIED, FAILED, SKIPPED]`; Test 2 -
`PARTIAL`, statuses `[VERIFIED, FAILED, VERIFIED]`, one provider request. Both assert the
failed read was attempted exactly once (`attempts["read"] == 1`).

## 6. Exact implementation changes

- `src/sunday/tools/mock_files.py`
  - Added `rename_target(path, new_name)` and `move_target(path, destination)`.
  - `_rename`, `_verify_rename`, `_move`, `_verify_move` now use these helpers so preflight
    and execution share one destination calculation.
- `src/sunday/core/task_manager.py::_preflight_resources`
  - Normalizes file source paths and move destinations with `normalize_virtual_path` (the
    same rule as execution); invalid paths return a failure string.
  - `file.trash` removes the path from the projected `files` set.
  - Rename/move reject an existing target (`"Virtual file <path> already exists."`) using
    the shared helpers; the plan is rejected before approval.
  - Browser: removed `tabs.add("<new>")`; explicit `tab_id` must exist in the initial
    simulated tabs. `browser.open`/`browser.search` never register a guessed base id; typed
    `$ref` dependencies resolve the generated id at execution. `$ref` arguments continue to
    defer to the existing typed validation.
  - Notes preflight unchanged (exact/unique case-insensitive/ambiguous rejection).
- `tests/unit/test_batch7c_resource_preflight.py`: 20 permanent integration tests using the
  real `AgentTaskManager`, scripted providers, executor spies and simulated state assertions.

## 7. Executor invocation counts and exact arguments (new tests)

| Workflow | Executor calls | Approval events | Outcome / state |
|---|---|---|---|
| Open Calculator + read `missing.txt` | 0 | 0 | FAILED; Calculator not opened; no step results |
| Two reads, second `missing.txt` | 0 | 0 | FAILED; state unchanged |
| Missing source rename / move / trash | 0 each | 0 each | FAILED; state unchanged; trash empty |
| Rename collision (`docs/readme.txt` -> `notes.md`) | 0 | 0 | FAILED; state unchanged |
| Move collision (`docs/readme.txt` -> `archive`) | 0 | 0 | FAILED; state unchanged |
| Trash then read `docs/readme.txt` | 0 | 0 | FAILED; state unchanged |
| Create `audit.txt` then read | 2: `file.create {"path":"audit.txt","content":"x"}`, `file.read {"path":"audit.txt"}` | 0 | COMPLETED; both VERIFIED; file exists with content `x` |
| Rename `docs/readme.txt` -> `archive.txt` then read new path | 2 exact calls | 1 | COMPLETED; both VERIFIED; content preserved at new path |
| Move `docs/readme.txt` -> `data` then read new path | 2 exact calls | 1 | COMPLETED; both VERIFIED; content preserved at new path |
| Read existing `tab1` | 1: `browser.read {"tab_id":"tab1"}` | 0 | COMPLETED; VERIFIED; state unchanged |
| Read missing explicit `tab9` | 0 | 0 | FAILED; state unchanged |
| Open URL then typed `$ref` read / summarize | 2 each: resolved second args `{"tab_id":"tab1"}` | 0 | COMPLETED; both VERIFIED; tab state created |
| Open URL then explicit guessed `tab1` or unrelated `tab9` | 0 | 0 | FAILED; no tab created; state unchanged |
| Valid trash with approval | 1: `file.trash {"path":"docs/readme.txt"}` | 1 | COMPLETED; file in `trashed` |
| Denied trash | 0 | 1 | BLOCKED; state unchanged |

The two migrated runtime-failure tests each attempted the failing read exactly once; the
independent continuation test made one provider request.

## 8. Valid dependency verification and preflight non-mutation

- Create-then-read, rename-then-read (new path), move-then-read (new path), and
  open-then-read/summarize through typed `$ref` are accepted by preflight and execute in
  order with verified results.
- `test_preflight_does_not_mutate_simulation_state` calls `_preflight_resources` directly on
  a valid plan (create/read/rename/read/trash) and an invalid trash-then-read plan and asserts
  the full simulated state view (snapshot, file contents, tab data, notes contents, trash,
  tab counter) is unchanged after both calls.

## 9. Static preflight versus unexpected runtime failures

- Static preflight detects only statically known availability problems and runs before
  approval and before any executor call. Rejected plans produce zero executor calls and no
  approval event.
- It is **not** a rollback or transactional guarantee. The migrated tests inject an
  unexpected execution-time failure into an otherwise valid plan:
  - Test 1: `PARTIAL`; completed step remains VERIFIED, failed step FAILED, dependent step
    SKIPPED; failed operation attempted once, not retried.
  - Test 2: `PARTIAL`; completed/failed/independent steps recorded as VERIFIED/FAILED/
    VERIFIED; one provider request; failed operation attempted once.
  - No false complete-success claim is made.

## 10. Security regression results

- Targeted security/dependency run (`tests/security`, `test_policy_approval.py`,
  `test_batch1_preexecution_validation.py`, `test_batch7c_resource_preflight.py`):
  **137 passed**, 0 failed, 0 errors, 0 skipped.
- Preserved and exercised: semantic validation, target grounding, multiplicity/ordering,
  negative restrictions, note/search payload boundaries, single-use approval binding and
  expiry, cancellation/deadline protection, typed `$ref` validation, ResourceGuard test
  isolation, and literal content protection.
- Preflight grants no authorization and does not replace existing checks. No newly identified
  security issue was recorded in this batch.

## 11. Full validation evidence

- First complete suite after corrections: **866 passed**, 0 failed, 0 errors, 0 skipped
  (29.905 s; 846 baseline + 20 new tests).
- Three consecutive complete runs: **866 passed**, 0 failed, 0 errors, 0 skipped in every run
  (28.240 s, 27.706 s, 27.270 s; all exit code 0).
- `pip check`: no broken requirements.
- `ruff check src tests`: clean (`All checks passed!`).
- `ruff format --check src tests`: clean (103 files already formatted).

## 12. Documentation

Created: `docs/PHASE_2_BATCH_7C_REPORT.md`.
Updated: `docs/PHASE_2_BATCH_7C_PROGRESS.md`, `docs/PHASE_STATUS.md`, `docs/SECURITY.md`,
`docs/TEST_MATRIX.md`.

## 13. Remaining limitations (OPEN)

- File/browser preflight covers resource availability only (notes, file paths and explicit
  simulated tabs); file contents, directory listings and other tool-specific state are not
  statically inspected.
- Runtime-generated browser tab ids remain validated through the typed `$ref` mechanism.
- Static preflight is not a rollback, transaction, or atomicity guarantee.
- In-flight concurrency verification (carried from 6A).
- Operation-family executor coverage gaps beyond the new file/browser preflight tests.
- Residual evaluation-preview privacy risk (SUNDAY's own preview text up to 200 characters).
- Live AI acceptance evaluation and manual GUI verification.
- Phase 2 remains **CONDITIONAL**; Phase 3 NOT started.

## 14. Batch 7C verdict and Batch 7D readiness

**Verdict: PASS OFFLINE within the tested scope.** The confirmed file preflight defects are
corrected with failing-first regressions; browser resource identity is verified and the
placeholder removed; runtime-failure tests remain valid; the complete suite is green.

Ready for Batch 7D planning after review of the OPEN items. Batch 7D has NOT been started.
