# PHASE 2 BATCH 1 - PROGRESS CHECKPOINT

## Current state

| Field | Value |
|---|---|
| Batch | 1 (SEC-001, SEC-002, SEC-003, EXEC-001) |
| Status | **PARTIAL / BLOCKED BY CONTEXT** - no production correction implemented yet |
| Recovery snapshot | `snapshots/phase2_batch1_prechange_20261222/` - 197 files, SHA-256 manifest verified (0 missing, 0 mismatches) |
| Baseline | 686 automated tests (last verified full run); `pip check`, `ruff check src tests`, `ruff format --check src tests` all clean at the start of this batch |
| Files modified | none |

## Completed in this pass

- M0: project identity verified (SUNDAY, `D:\Project Work\sunday`), recovery snapshot created and verified, baseline checks recorded.
- Issue root causes re-confirmed from the preserved independent evaluation evidence:
  - SEC-001 (EN026): "leave Notepad closed" is not treated as a restriction, and a Notepad open was executed and verified.
  - SEC-002 (HG016): a note-read with an invented multi-word generic title passed grounding and executed (then failed).
  - SEC-003 (HG020): the article "ek" was captured as a note title in the deterministic route; the first step executed before the second failed.
  - EXEC-001: the same records prove that a later-step failure does not prevent earlier execution.

## Remaining work (exact continuation)

1. Reproduce failing-first with permanent tests (suggested `tests/security/test_batch1_restrictions.py`,
   `tests/security/test_batch1_target_grounding.py`, `tests/unit/test_batch1_preexecution_validation.py`):
   - EN026 through `AgentTaskManager`: only `app.open(calculator)`, no Notepad, executor spy counts 1.
   - HG016 with a scripted provider proposing a filler title: waiting_clarification, 0 executor calls.
   - HG020: waiting_clarification, 0 executor calls, calculator not opened.
   - A multi-step plan whose second step has an invalid target: 0 executor calls.
2. Implement in `src/sunday/core/intent.py`, `semantic_validator.py`, `task_manager.py`:
   - restriction forms ("leave/keep X closed", "without opening X", "only X, not Y", Hindi/Hinglish equivalents) with scope, applied to every plan source in the semantic layer;
   - filler/generic token rejection for target arguments (multi-word included), clause-scoped positive evidence;
   - pre-execution validation of every step (schema, target grounding, restrictions, ordering, dependencies) before executing the first step; no simulation on any failure.
3. Run targeted tests, then the full suite three consecutive times.
4. Complete `docs/PHASE_2_BATCH_1_REPORT.md`, `docs/SECURITY.md`, `docs/TEST_MATRIX.md`, `docs/PHASE_STATUS.md`.

## Why this pass stopped

The session's context budget was exhausted after M0. Per the batch instructions
(section 14), progress is checkpointed here rather than starting unverifiable production
edits to a P0 security area. No partial or blind change was left in the tree.

## Recovery instructions

1. `git status --short` - the tree is unchanged by this pass.
2. `.\.venv\Scripts\python.exe -m pytest -q` - expect the known baseline.
3. Resume from step 1 above with a fresh context.
