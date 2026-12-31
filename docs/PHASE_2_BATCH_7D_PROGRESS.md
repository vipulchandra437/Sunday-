# PHASE 2 BATCH 7D - PROGRESS CHECKPOINT

| Field | Value |
|---|---|
| Batch | 7D in-flight concurrency, operation-family manager-spy coverage, persisted evaluation-privacy correction |
| Status | **PASS OFFLINE within the tested scope** - completed |
| HEAD at start | `113f12f` (Batch 7D work was uncommitted on top of the Batch 7C working tree) |
| Baseline | 866 passed (846 at HEAD + 20 uncommitted Batch 7C tests) |
| Recovery snapshot | `snapshots/phase2_batch7d_prechange_20261227/`: 235 files; manifest verified before changes |
| Master audit | `SUNDAY_Audit_and_Build_Plan.md` is **not available locally** (disclosed) |
| Working tree | Uncommitted Batch 7C and 7D changes preserved; no commit, push, reset, clean or stash performed |

## Mandatory reviews

Read: `AGENTS.md`, `docs/PHASE_STATUS.md`, `docs/SECURITY.md`, `docs/TEST_MATRIX.md`,
`docs/PHASE_2_BATCH_7C_PROGRESS.md`, `docs/PHASE_2_BATCH_7C_REPORT.md`. Verified root
`D:\Project Work\sunday`, branch `main`, HEAD `113f12f`, and dirty status before changes.
`SUNDAY_Audit_and_Build_Plan.md` is absent; local audit documents were used.

## Goal 1 - event-controlled concurrency and in-flight truthfulness

Implemented:

- `src/sunday/core/schemas.py`: added `ToolStatus.UNKNOWN_OUTCOME`.
- `src/sunday/core/executor.py`: `SimulatedExecutor` tracks whether tool execution is in
  flight with a `threading.Event` set immediately before `spec.execute` and cleared in
  `finally`. Cancellation before dispatch remains `CANCELLED`. Cancellation after a tool has
  run during the call returns `UNKNOWN_OUTCOME` with an honest message; timeout still returns
  `TIMEOUT`.
- `src/sunday/core/task_manager.py`:
  - Added `IN_FLIGHT_CANCEL_MESSAGE` and `IN_FLIGHT_TIMEOUT_MESSAGE`: the step outcome is
    unknown, earlier verified results are preserved, nothing is retried and no rollback is
    claimed.
  - Deadline expiry checks `executor.in_flight`: in-flight steps finish as
    `UNKNOWN_OUTCOME`; otherwise the existing `EXPIRED`/`TIMEOUT_MESSAGE` path is unchanged.
  - `_simulate` maps an `UNKNOWN_OUTCOME` result to `FAILED` step record plus
    `UNKNOWN_OUTCOME` task state, without entering verification.
  - Added a terminal-state guard before verification so a late result cannot revive a task
    whose deadline already published an outcome. No automatic retry path was added.

Added `tests/unit/test_batch7d_concurrency.py` (6 tests, all passing):

1. Cancel during in-flight operation -> task `UNKNOWN_OUTCOME`, no rollback claim, no retry,
   in-flight simulated mutation may remain (`state.volume == 25`).
2. Deadline during in-flight operation -> `UNKNOWN_OUTCOME`; late result cannot revive the
   task; no retry and no duplicate final event.
3. Cancel before dispatch -> simulated tool spec called zero times; state unchanged;
   executor wrapper was entered once and returned `CANCELLED`.
4. Cancel after first verified step -> second step never dispatched; first verified result
   preserved.
5. Fake-clock deadline after first verified step -> second step never dispatched; state
   `EXPIRED`; first result preserved.
6. Direct executor: pre-call cancel is `CANCELLED`; in-call cancel is `UNKNOWN_OUTCOME`.

Existing `test_batch2_deadline_expiry.py` (including the delayed-wrapper-before-real-execute
test, which remains `EXPIRED` with zero mutation) and `test_simulation.py` pass unchanged.

## Goal 2 - AgentTaskManager-level executor-spy operation families

Added `tests/unit/test_batch7d_operation_families.py` (26 tests, all passing) using the real
`AgentTaskManager`, scripted providers, an executor spy recording tool/args and call counts,
simulated tool execution only, and exact invocation/approval assertions for accepted and
rejected plans. Covered:

- `app.focus` / `app.close` / `app.open`: valid targets, wrong/invalid targets, ordering,
  approval binding, denial, and deterministic fast-path override of model replies.
- `browser.search`: valid/invalid target, exact args, and `search -> read` typed `$ref`
  resolution to `tab1`; `browser.open` wrong URL rejected with zero calls.
- `file.list` / `file.search`: valid targets and invalid arguments/targets with zero calls.
- `note.create` / `note.read` / `note.list`: valid, wrong title, missing note preflight,
  overwrite approval, denial, invalid list arguments.
- `system.status` / `system.battery` / `system.memory`: deterministic exact calls; reversed
  model order cannot rewrite deterministic order.
- `system.volume` / `system.brightness`: single calls, ordering, wrong target/value,
  out-of-range value, zero calls on rejection.
- `system.lock` / `system.shutdown` / `system.restart`: approval required, denial blocks with
  zero calls, wrong tool rejected before approval or execution with zero calls.

Combined with the existing Batch 7C file/browser preflight tests, all 25 registered simulated
tools have manager-level executor-spy evidence. The per-tool matrix is in
`docs/PHASE_2_BATCH_7D_REPORT.md` section 7 and `docs/TEST_MATRIX.md` section 21.

## Goal 3 - persisted evaluation output privacy

Inspection confirmed user-content exposures in `scripts/phase2_2_evaluation.py` persisted
records and derived checkpoint/report output:

1. Persisted `steps` arguments used `redact_arguments`, which kept short sensitive values,
   showed the prefix of long values and kept numeric values. This affected both end-to-end
   and planner records.
2. Persisted planner `error` was truncated to 200 characters without removing plan argument
   values.
3. Persisted planner `semantic_problems` were stored unsanitized and embedded quoted values.
4. Persisted `final_preview` was truncated to 200 characters before removing private values,
   so a value crossing the boundary could leak a prefix; scoring also saw the truncated
   preview rather than the full reply.

Failing-first evidence: `tests/unit/test_batch7d_privacy.py` (5 tests) failed on all 5 tests
against the pre-fix evaluator, then passed after the correction.

Correction implemented (only evaluator persistence in `scripts/phase2_2_evaluation.py`; raw
in-memory scoring preserved; `EVALUATOR_VERSION` remains `"2.2.4"`; checkpoint compatibility
tests untouched):

- `_redact_persisted_args`: keeps argument names/tool, replaces every top-level value with
  `<redacted>`.
- `_sanitize_text` and `_private_values`: replace private string plan-argument values
  (length >= 2, longest first), then quoted literals (`'...'`, `"..."`, smart quotes), with
  `<redacted>`.
- End-to-end runner: scoring sees the full `final_message` for non-chat replies; persisted
  preview is sanitized from the full message before `[:200]`; chat replies remain
  `<chat reply omitted>`. Persisted step args are redacted.
- Planner runner: scoring sees raw steps/error/problems; persisted `error` is sanitized from
  the full error then truncated to 200 characters; persisted steps use redacted args;
  persisted `semantic_problems` are the first 5 problems, each sanitized.
- Checkpoint/report inherit sanitized runner records; existing `test_phase2_2_provider_selection.py`
  and `test_task_correctness_v2.py` pass together with the new tests.

## Targeted verification

- Focused Batch 7D/privacy/concurrency/operation-family/7C/deadline/simulation/evaluator run:
  **105 passed** in 3.58 s, exit 0, 0 failed/errors/skipped.
- Targeted security/regression run (`tests/security` plus
  `test_batch7d_concurrency.py`, `test_batch7d_operation_families.py`,
  `test_batch7d_privacy.py`, `test_batch7c_resource_preflight.py`): **137 passed** in 6.91 s,
  exit 0, 0 failed/errors/skipped.
- `pip check`: `No broken requirements found.`
- `ruff check src tests`: `All checks passed!`
- `ruff check scripts/phase2_2_evaluation.py`: `All checks passed!`
- `ruff format --check src tests`: `106 files already formatted`.
- `ruff format --check scripts/phase2_2_evaluation.py`: `1 file already formatted`.

## Complete offline validation (3 consecutive runs)

Command (PowerShell, UTF-8 enabled, output redirected to a log; exit code captured):

```powershell
cmd /c "set PYTHONUTF8=1&& .venv\Scripts\python.exe -m pytest"
```

| Run | Result | Duration | Exit |
|---|---|---|---|
| 1 | **903 passed**, 0 failed/errors/skipped | 26.80 s | 0 |
| 2 | **903 passed**, 0 failed/errors/skipped | 30.75 s | 0 |
| 3 | **903 passed**, 0 failed/errors/skipped | 27.95 s | 0 |

903 = 866 Batch 7C baseline + 5 privacy + 6 concurrency + 26 operation-family tests.

## Files changed by Batch 7D

- `scripts/phase2_2_evaluation.py`
- `src/sunday/core/executor.py`
- `src/sunday/core/schemas.py`
- `src/sunday/core/task_manager.py`
- `tests/unit/test_batch7d_concurrency.py` (new)
- `tests/unit/test_batch7d_operation_families.py` (new)
- `tests/unit/test_batch7d_privacy.py` (new)
- `docs/PHASE_2_BATCH_7D_PROGRESS.md` (new)
- `docs/PHASE_2_BATCH_7D_REPORT.md` (new)
- `docs/PHASE_STATUS.md`, `docs/SECURITY.md`, `docs/TEST_MATRIX.md`, `docs/DECISIONS.md` (updated)

Batch 7C uncommitted files remain preserved and were not reverted.

## Final state and open limitations

Batch 7D is **PASS OFFLINE within the tested scope**. Local changes remain uncommitted; no
commit or push was performed. Phase 3 has NOT started.

Open limitations:

- Historical evaluation outputs under `%LOCALAPPDATA%\SUNDAY\eval\` and the legacy
  `scripts/phase2_1_live_evaluation.py` still contain older exposures; they were not rewritten.
- Sanitization is exact private-value and quoted-literal based; arbitrary model paraphrase of
  private content is not guaranteed to be caught.
- Semantic validation accepts `file.list {"directory": "data"}` for the request
  `"List files in docs."`; wrong-directory target grounding for `file.list` remains an observed
  gap (the new test covers valid `docs` and schema-invalid `../secret` only).
- In-flight simulated tool execution may have already mutated simulated state; the outcome is
  reported `UNKNOWN_OUTCOME` and no rollback is claimed.
- All 25 tools remain simulated; no real OS action exists.
- Live AI acceptance evaluation and manual GUI verification remain open; Phase 2 remains
  **CONDITIONAL**.
