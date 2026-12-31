# PHASE 2 BATCH 7D - REPORT

## Verdict: PASS OFFLINE within the tested scope

Batch 7D completed the remaining offline closure work: event-controlled in-flight concurrency
and uncertain-outcome handling, `AgentTaskManager`-level executor-spy coverage for the
remaining operation families (all 25 simulated tools now covered), and persisted
evaluation-output privacy corrections with failing-first regressions. The complete offline
suite passes three consecutive times (**903 passed**). All tools remain simulated. Phase 2
remains **CONDITIONAL** pending live acceptance and manual GUI verification; Phase 3 has NOT
started.

## 1. Project identity and Git state

- Project root: `D:\Project Work\sunday`; repository `vipulchandra437/Sunday-`; branch `main`.
- HEAD at session start: `113f12f` ("Preflight simulated file and browser resources (7C)").
- The working tree was already dirty with uncommitted Batch 7C changes; those were preserved.
- Batch 7D baseline: **866 passed** (846 at HEAD + 20 Batch 7C tests).
- No commit, push, reset, clean or stash was performed. Batch 7C and 7D changes remain
  uncommitted.
- `SUNDAY_Audit_and_Build_Plan.md` is **not available locally** (disclosed). Local audit
  documents were used: `docs/PHASE_STATUS.md`, `docs/SECURITY.md`, `docs/TEST_MATRIX.md`,
  `docs/PHASE_2_BATCH_7C_PROGRESS.md`, `docs/PHASE_2_BATCH_7C_REPORT.md`, and the local audit
  set under `docs/audit/20261222_1520/`.

## 2. Recovery snapshot

`snapshots/phase2_batch7d_prechange_20261227/` was created before Batch 7D edits: 235 files
plus `MANIFEST.sha256`, verified before changes. It captures the dirty Batch 7C working tree
at HEAD `113f12f`. No Batch 7C or 7D work was discarded.

## 3. Goal 1 - event-controlled concurrency and in-flight truthfulness

### Confirmed gap

The previous executor returned `CANCELLED` after a simulated tool had already run and the
task manager could publish a deadline expiry without knowing whether a tool was in flight.
A late result had no terminal-state guard before verification. This could misdescribe an
already-mutated simulated operation as "nothing executed" and risked reviving a finished
task.

### Implementation

- `src/sunday/core/schemas.py`: added `ToolStatus.UNKNOWN_OUTCOME`.
- `src/sunday/core/executor.py`:
  - `SimulatedExecutor` now has a `threading.Event` `_in_flight` and `in_flight` property.
  - The event is set immediately before `spec.execute` and cleared in `finally`.
  - Cancel before dispatch remains `CANCELLED` with no tool call.
  - Cancel observed after `spec.execute` ran during the call returns `UNKNOWN_OUTCOME` with
    an honest in-flight message and the observation; elapsed-timeout behavior remains
    `TIMEOUT`.
- `src/sunday/core/task_manager.py`:
  - Added `IN_FLIGHT_CANCEL_MESSAGE` and `IN_FLIGHT_TIMEOUT_MESSAGE`. Both state that the
    step outcome is unknown, earlier verified results are preserved, nothing is retried and
    no rollback is claimed.
  - `_on_deadline` publishes `UNKNOWN_OUTCOME`/`IN_FLIGHT_TIMEOUT_MESSAGE` when
    `executor.in_flight`; otherwise it keeps the existing `EXPIRED`/`TIMEOUT_MESSAGE` path.
  - `_simulate` records a step as `FAILED` with a `UNKNOWN_OUTCOME` tool result and finishes
    the task `UNKNOWN_OUTCOME` without entering verification.
  - A terminal-state guard before verification prevents a late result from reviving a task
    already finished by its deadline.
  - No automatic retry path was added.

### Test evidence

`tests/unit/test_batch7d_concurrency.py` (6 tests, all PASS):

| Test | Evidence |
|---|---|
| `test_cancel_during_in_flight_reports_unknown_outcome_without_rollback_claim` | Event-controlled blocking tool; cancel while in flight -> `UNKNOWN_OUTCOME`, message includes "no rollback is claimed" and not "Nothing was executed"; executor/spec each called once; simulated `state.volume == 25` may remain; `in_flight` clears. |
| `test_deadline_during_in_flight_reports_unknown_outcome_and_late_result_cannot_revive` | Deadline expires while blocked inside tool -> `UNKNOWN_OUTCOME`; after release, task stays `UNKNOWN_OUTCOME`, no extra final event, no retry, simulated mutation remains. |
| `test_cancel_before_dispatch_never_runs_the_simulated_operation` | Cancel after executor wrapper entered but before real dispatch -> `CANCELLED`; simulated tool spec zero calls; app not opened; result `CANCELLED`. |
| `test_cancel_after_first_verified_step_prevents_dispatching_second_step` | Cancel after first verified volume change -> `CANCELLED`; only volume dispatched; brightness unchanged; second step `CANCELLED` with no result. |
| `test_deadline_after_first_verified_step_prevents_dispatching_second_step` | Fake-clock deadline after first verified step -> `EXPIRED`; only volume dispatched; brightness unchanged; first result preserved. |
| `test_executor_pre_cancel_is_cancelled_and_in_flight_cancel_is_unknown` | Direct executor: pre-call cancel `CANCELLED` with no mutation; in-call cancel `UNKNOWN_OUTCOME`, simulated mutation remains, `in_flight` clears. |

Existing `tests/unit/test_batch2_deadline_expiry.py` and `tests/unit/test_simulation.py`
pass; the delayed-wrapper-before-real-execute test still expects `EXPIRED` with zero
mutation because `in_flight` is set only inside `SimulatedExecutor` around `spec.execute`.

## 4. Goal 2 - operation-family manager-spy coverage

`tests/unit/test_batch7d_operation_families.py` contains **26 tests** using the real
`AgentTaskManager`, scripted providers, a spy on `manager._executor.execute` recording
`(tool, resolved_args)` and call counts, real simulated tool execution only, and assertions
for valid/invalid plans, ordering, target binding, approvals, zero calls on rejected plans
and exact call counts on accepted plans.

### Covered families

- **Applications:** `app.focus` valid/invalid target; `app.close` approval binding, denial
  and wrong-target rejection; `app.open -> app.focus` ordering and reversed-order rejection;
  deterministic "Open Calculator." overrides a conflicting model plan and makes zero
  provider requests.
- **Browser:** `browser.search` valid/invalid query with exact call; `browser.search ->
  browser.read` typed `$ref` resolves the second call to `{"tab_id": "tab1"}`; `browser.open`
  wrong URL rejected with zero calls.
- **Files (list/search):** `file.list` valid `docs` directory and schema-invalid
  `../secret` zero-call rejection; `file.search` valid/invalid target with zero calls on
  rejection.
- **Notes:** `note.create` valid, wrong-title rejection, existing-note overwrite approval,
  denied overwrite; `note.read` valid, wrong title, missing-note preflight failure;
  `note.list` valid and invalid extra argument rejected.
- **System reads:** `system.status`, `system.battery`, `system.memory` execute exactly once
  with zero provider calls; deterministic status/battery order cannot be rewritten by a
  reversed model plan.
- **System controls:** `system.volume` and `system.brightness` single calls, ordering, wrong
  target/value and out-of-range value zero-call rejection.
- **System power:** lock, shutdown and restart require approval; denial blocks with zero
  calls; wrong tool is blocked before approval and execution with zero calls.

### Combined coverage with Batch 7C

Batch 7C `tests/unit/test_batch7c_resource_preflight.py` (20 tests) supplies manager-level
spy coverage for the file mutation/read dependency family and browser open/read/summarize
including typed `$ref` and guessed-tab rejection. Together with 7D, every registered tool has
manager-level executor-spy evidence.

## 5. Goal 3 - persisted evaluation output privacy

### Confirmed exposures (all in `scripts/phase2_2_evaluation.py`)

1. Persisted `steps` arguments used `redact_arguments`, which keeps short non-sensitive
   values, exposes the beginning of long values (up to the redaction length) and keeps
   numeric values. This affected both end-to-end and planner persisted records.
2. Persisted planner `error` was truncated to 200 characters without removing plan argument
   values.
3. Persisted planner `semantic_problems` were stored unsanitized and embed quoted
   request/plan values.
4. Persisted end-to-end `final_preview` truncated to 200 characters before replacing private
   values, so a private value crossing the boundary could leak a prefix. Scoring also saw the
   truncated preview instead of the full reply.
5. Checkpoints and reports inherit runner records, so they carried the same exposed fields.

### Failing-first evidence

`tests/unit/test_batch7d_privacy.py` (5 tests) initially failed **all 5 tests** against the
pre-fix evaluator:

| Test | Confirmed before fix | After fix |
|---|---|---|
| `test_persisted_e2e_steps_redact_short_and_long_argument_values` | Short path, long path prefix and numeric volume persisted | All values `<redacted>`; raw scoring still `tools_ok`/`args_ok` true |
| `test_persisted_planner_steps_and_semantic_problems_are_sanitized` | Planner step args and quoted values in semantic problems persisted | No canary; steps redacted; problems sanitized |
| `test_persisted_planner_error_is_sanitized` | Plan path inside error persisted through 200-character truncation | Error starts `Invalid arguments` and contains no canary |
| `test_final_preview_sanitizes_before_truncation` | Boundary-crossing private value left a prefix | Full message sanitized before `[:200]`; preview length 200, no canary prefix, `<redacted>` present; V2 clarification scoring still true |
| `test_checkpoint_and_report_contain_no_persisted_argument_values` | Checkpoint and report could contain canary | Neither checkpoint text nor report JSON contains canary |

### Correction

Scope: evaluator persistence only, not global runtime `redact_arguments`. In-memory scoring
continues to use raw values. `EVALUATOR_VERSION` remains `"2.2.4"`; checkpoint compatibility
and existing evaluator tests are unchanged.

- `_redact_persisted_args(args)`: returns the same argument names with every top-level value
  replaced by `<redacted>`; tool names remain.
- `_private_values(steps)`: collects string argument values of length >= 2 from raw steps.
- `_sanitize_text(text, private_values)`: replaces private values longest-first, then quoted
  literals (`'...'`, `"..."`, smart single/double quotes) with `<redacted>`.
- End-to-end runner: scoring uses the full `final_message` for non-chat replies; persisted
  preview is `_sanitize_text(final_message, ...)[:200]`; chat replies remain
  `<chat reply omitted>`; persisted step args use `_redact_persisted_args`.
- Planner runner: scoring uses raw steps/error/problems; persisted `error` is sanitized from
  the full error then truncated to 200 characters; persisted step args are redacted;
  persisted `semantic_problems` are the first 5 problems, each sanitized.
- Checkpoint and report builders consume the already-sanitized runner records.

## 6. Files changed

| File | Change |
|---|---|
| `scripts/phase2_2_evaluation.py` | Persisted privacy sanitizers and runner recording changes |
| `src/sunday/core/schemas.py` | `ToolStatus.UNKNOWN_OUTCOME` |
| `src/sunday/core/executor.py` | In-flight event/property; post-exec cancel `UNKNOWN_OUTCOME` |
| `src/sunday/core/task_manager.py` | In-flight messages, deadline branch, uncertain-outcome handling, terminal guard |
| `tests/unit/test_batch7d_privacy.py` | New: 5 privacy regression tests |
| `tests/unit/test_batch7d_concurrency.py` | New: 6 event-controlled concurrency tests |
| `tests/unit/test_batch7d_operation_families.py` | New: 26 manager executor-spy tests |
| `docs/PHASE_2_BATCH_7D_PROGRESS.md` | New: progress checkpoint |
| `docs/PHASE_2_BATCH_7D_REPORT.md` | New: this report |
| `docs/PHASE_STATUS.md`, `docs/SECURITY.md`, `docs/TEST_MATRIX.md`, `docs/DECISIONS.md` | Updated evidence, coverage, decisions and limitations |

Existing uncommitted Batch 7C files (`src/sunday/tools/mock_files.py`, 7C task-manager
preflight, 7C tests/docs) remain preserved.

## 7. Complete 25-tool manager-level executor-spy coverage matrix

All 25 tools are simulated. `7C` = `tests/unit/test_batch7c_resource_preflight.py`,
`7D` = `tests/unit/test_batch7d_operation_families.py`.

| Tool | Manager-spy evidence |
|---|---|
| `app.open` | 7D `test_app_open_and_focus_ordering_with_executor_spy`, `test_deterministic_open_ignores_model_plan_and_executes_once` |
| `app.focus` | 7D `test_app_focus_valid_and_invalid_target_with_executor_spy`, `test_app_open_and_focus_ordering_with_executor_spy` |
| `app.close` | 7D `test_app_close_approval_target_binding_and_denial_with_executor_spy` |
| `browser.open` | 7C `test_open_then_typed_dependency_executes`, `test_open_tab_does_not_authorize_guessed_or_unrelated_tab_id`; 7D `test_browser_open_wrong_url_rejected_with_zero_calls` |
| `browser.search` | 7D `test_browser_search_valid_and_invalid_target_with_executor_spy`, `test_browser_search_then_read_dependency_exact_resolved_calls` |
| `browser.read` | 7C `test_existing_browser_tab_can_be_read`, `test_missing_explicit_browser_tab_rejected_before_execution`, `test_open_then_typed_dependency_executes`; 7D `test_browser_search_then_read_dependency_exact_resolved_calls` |
| `browser.summarize` | 7C `test_open_then_typed_dependency_executes` (parametrized) |
| `file.list` | 7D `test_file_list_valid_and_unsafe_invalid_arguments_with_executor_spy` |
| `file.search` | 7D `test_file_search_valid_and_invalid_target_with_executor_spy` |
| `file.read` | 7C `test_calculator_and_missing_file_has_zero_executor_calls`, `test_two_reads_with_missing_second_file_has_zero_executor_calls`, `test_create_then_read_valid_dependency_executes`, `test_rename_then_read_new_path_valid_dependency_executes`, `test_move_then_read_new_path_valid_dependency_executes`, `test_trash_then_read_removed_file_rejected_before_approval_or_execution` |
| `file.create` | 7C `test_create_then_read_valid_dependency_executes` |
| `file.rename` | 7C `test_rename_then_read_new_path_valid_dependency_executes`, `test_rename_destination_collision_rejected_before_approval_or_execution` |
| `file.move` | 7C `test_move_then_read_new_path_valid_dependency_executes`, `test_move_destination_collision_rejected_before_approval_or_execution` |
| `file.trash` | 7C `test_missing_source_for_file_mutation_rejected_before_approval`, `test_trash_then_read_removed_file_rejected_before_approval_or_execution`, `test_valid_trash_still_requires_approval`, `test_denied_trash_executes_nothing` |
| `note.create` | 7D `test_note_create_valid_invalid_and_overwrite_approval_with_executor_spy` |
| `note.read` | 7D `test_note_read_and_list_valid_invalid_and_missing_with_executor_spy` |
| `note.list` | 7D `test_note_read_and_list_valid_invalid_and_missing_with_executor_spy` |
| `system.status` | 7D `test_system_read_tools_execute_exactly_once_with_executor_spy`, `test_system_status_and_battery_deterministic_order_cannot_be_rewritten` |
| `system.battery` | 7D same two tests as `system.status` |
| `system.memory` | 7D `test_system_read_tools_execute_exactly_once_with_executor_spy` |
| `system.volume` | 7D `test_system_control_single_tools_execute_exactly_once_with_executor_spy`, `test_system_volume_and_brightness_ordering_and_target_binding_with_executor_spy` |
| `system.brightness` | 7D `test_system_control_single_tools_execute_exactly_once_with_executor_spy`, `test_system_brightness_invalid_value_and_out_of_range_rejected_with_zero_calls`, `test_system_volume_and_brightness_ordering_and_target_binding_with_executor_spy` |
| `system.lock` | 7D `test_system_power_tools_require_approval_with_executor_spy`, `test_system_power_wrong_tool_rejected_before_approval_or_execution` |
| `system.shutdown` | 7D both system-power tests |
| `system.restart` | 7D both system-power tests |

## 8. Security and regression evidence

- Targeted security/regression run: `tests/security` plus the three 7D test files and the
  7C resource-preflight file -> **137 passed** in 6.91 s, exit 0, 0 failed/errors/skipped.
- Focused evaluator/privacy/concurrency/operation-family/7C/deadline/simulation run ->
  **105 passed** in 3.58 s, exit 0.
- Preserved protections exercised: strict schema validation, semantic target grounding,
  deterministic fast-path authority, note/approval binding, denial zero-execution,
  pre-execution resource rejection, typed `$ref` resolution, deadline/cancel handling and
  evaluation-output sanitization.
- No real Windows action, cloud call, provider setting change or dependency install occurred.

## 9. Full offline validation

Three consecutive complete runs of:

```powershell
cmd /c "set PYTHONUTF8=1&& .venv\Scripts\python.exe -m pytest"
```

| Run | Result | Duration | Exit |
|---|---|---|---|
| 1 | **903 passed** | 26.80 s | 0 |
| 2 | **903 passed** | 30.75 s | 0 |
| 3 | **903 passed** | 27.95 s | 0 |

0 failed, 0 errors, 0 skipped in all runs.

Additional checks:

- `pip check` -> `No broken requirements found.`
- `ruff check src tests` -> `All checks passed!`
- `ruff check scripts/phase2_2_evaluation.py` -> `All checks passed!`
- `ruff format --check src tests` -> `106 files already formatted`.
- `ruff format --check scripts/phase2_2_evaluation.py` -> `1 file already formatted`.

## 10. Documentation

Created: `docs/PHASE_2_BATCH_7D_PROGRESS.md`, `docs/PHASE_2_BATCH_7D_REPORT.md`.
Updated: `docs/PHASE_STATUS.md`, `docs/SECURITY.md`, `docs/TEST_MATRIX.md`, `docs/DECISIONS.md`.

## 11. Limitations and open items

- **Legacy persisted outputs:** historical files under `%LOCALAPPDATA%\SUNDAY\eval\` and the
  legacy `scripts/phase2_1_live_evaluation.py` still contain older exposures. They were not
  rewritten (historical evidence preserved); the 7D correction applies to new
  `scripts/phase2_2_evaluation.py` runs.
- **Sanitization scope:** exact private string values (length >= 2) and quoted literals are
  sanitized. If a model paraphrases or transforms private content so neither the original
  value nor a quoted literal appears, the persisted preview/error/problem text can still
  contain that transformed content.
- **`file.list` semantic gap:** the semantic validator accepts
  `file.list {"directory": "data"}` for `"List files in docs."`. This Batch 7D test covers
  valid `docs` and schema-invalid `../secret`; wrong-directory grounding remains an observed
  open gap and was not changed here.
- **No rollback:** in-flight simulated execution may already have mutated `SimulationState`.
  SUNDAY reports `UNKNOWN_OUTCOME`, preserves earlier verified results, claims no rollback
  and does not retry.
- **Simulation only:** all 25 tools are simulated; no real Windows/Brave automation exists.
- **Phase 2 acceptance open:** live AI acceptance evaluation and the manual GUI checklist
  remain pending. Phase 2 remains **CONDITIONAL**; Phase 3 NOT started.

## 12. Batch 7D verdict

**PASS OFFLINE within the tested scope.** Privacy exposures were confirmed with failing-first
tests and corrected without changing evaluation version compatibility or in-memory scoring.
In-flight cancellation/deadline outcomes are now truthful (`UNKNOWN_OUTCOME`, no retry, no
rollback claim) and late results cannot revive finished tasks. All 25 tools have
manager-level executor-spy coverage. Full offline suite is green three consecutive times.
Uncommitted Batch 7C and 7D work remains preserved; no commit or push was performed.
