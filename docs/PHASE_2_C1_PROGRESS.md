# SUNDAY - Correction C1 Progress Checkpoint

## Current state

| Field | Value |
|---|---|
| Correction | C1 - missing target validation and multilingual clarification |
| Status | **PASS (offline)**; live verification NOT_RUN |
| Recovery snapshot | `snapshots/phase2_c1_prechange_20261221_2158/` (151 files, SHA-256 manifest verified) |
| Baseline | 515 tests passed before the correction |
| Final offline | **559 tests passed**, 0 failed, 0 skipped; ruff check/format clean; `pip check` clean |
| Modified files | `src/sunday/core/semantic_validator.py`; tests `test_phase2_1_regressions.py`, `test_task_manager.py`, `test_agent_ui.py`, `tests/security/test_phase2_1_security.py`, `test_eval_scoring.py`; new `tests/unit/test_phase2_3_c1_target_grounding.py` |
| Evidence | `%LOCALAPPDATA%\SUNDAY\eval\completion\r9_120.json` (historical run, unchanged) |

## Completed tasks

- Root cause verified: the semantic validator checked operation relevance but not target
  provenance; a model-supplied string argument was accepted as long as the tool was relevant.
- Target grounding added for `note.read.title`, `file.read/trash/rename/move.path`,
  `file.rename.new_name`, `file.move.destination`, `browser.open.url`, `browser.search.query`,
  `file.search.query`, `app.open/close/focus.app_id`.
- Generic object nouns (`note`, `my note`, `file`, `the file`, `मेरा नोट`, `mera note`, ...) never
  identify a target. Explicitly named targets (even in quotes, after `titled`/`named`/`called`)
  remain valid. A trusted deterministic extraction (including a clarification follow-up) is
  evidence. Typed `$ref` dependencies are validated separately.
- Search terms are grounded by token overlap with the request.
- No execution: incomplete plans are clarified before simulation; the executor is spied in
  tests and never called.

## Remaining limitations

- Live model verification of P022/P060/P061/P100 is NOT_RUN (no live evaluation in this
  correction). The deterministic layers are proven, not the model's improvement.
- Layer A (early deterministic clarification for missing targets) was not added: the semantic
  layer already produces the required clarification without executing anything.
- Follow-up resolution for note/file targets beyond the existing app follow-up is not
  implemented.

## Next exact action

When approved, run the focused live verification in `docs/PHASE_2_C1_REPORT.md` against the
four cases and generalization cases.
