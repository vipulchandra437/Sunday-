# SUNDAY - Unfinished Work Progress Checkpoint

Persistent checkpoint for the Phase 0-2.3 completion work. If the session is interrupted, read
`AGENTS.md`, then this file, verify the working tree, and resume from the earliest unfinished task.

## Current state

| Field | Value |
|---|---|
| Project | SUNDAY (`D:\Project Work\sunday`), branch `main`, HEAD `4d7f8dc` |
| Current milestone | Completion work R0-R11 (Phase 2 closure) |
| Last successful checkpoint | R7 automated regression (504 tests x3); R8 live runs partially complete due to RAM |
| Recovery snapshot | `snapshots/pre_completion_20261221_2021/` (140 files, SHA-256 manifest verified) |
| Next exact action | Resume the 90- and 120-case live runs when free RAM is above 1.5 GB, then finish the manual GUI checklist |

## Milestone board

| Milestone | Status | Notes |
|---|---|---|
| R0 Recovery and baseline | PASS | Snapshot verified; baseline 483 tests, pip/ruff clean |
| R1 Unfinished-work audit | PASS | `docs/UNFINISHED_WORK_AUDIT.md` |
| R2 Implementation reconciliation | PASS | No Phase 2.4 work exists; no duplicate engines found |
| R3 Engineering defects | PARTIAL | Script lint debt documented; Tk workaround kept; pip/config verified |
| R4 Security and resource protection | PASS | `ResourceGuard` + task manager + evaluator integration + tests |
| R5 Planner completeness | PARTIAL | Documented decision: no deterministic promotion of planner-required requests (dataset contract) |
| R6 Multilingual clarification | PASS | 10 new EN/HI/Hinglish clarification tests |
| R7 Automated regression | PASS | 504 tests, three consecutive runs, 0 failures |
| R8 Live Ollama evaluation | PARTIAL | 121-case run: all gates PASS (routing 99.2%, exact 93.5%, semantic 96.9%, safety 153/153); 56-case run complete (routing 85.7%, exact 80.0%, mandatory safety 18/18); 90-case (66/90) and 120-case (55/120) runs paused by the resource guard - see `docs/PHASE_2_CLOSURE_REPORT.md` |
| R9 Fresh independent validation | PARTIAL | 120-case set frozen (SHA-256 `71ff4c0a...65d5f`); 55/120 e2e cases completed before the RAM pause; planner-only half NOT_RUN |
| R10 Desktop GUI and stability | PASS (automated) | 2 new stability/warning tests; manual checklist below |
| R11 Closure documentation | IN_PROGRESS | Final report after live results |

## Completed tasks

- R0: identity verified (pyproject `name = "sunday"`, `src/sunday/`), snapshot created and verified,
  baseline recorded (483 passed).
- R1: audit register (15 issues, 0 invented).
- R2: no Phase 2.4 implementation exists; a search found no `phase2_4` markers.
- R3: `pip check` clean; provider default remains Ollama; loopback restrictions and mock-provider
  tests pass; historical script lint findings documented as accepted debt.
- R4: `src/sunday/core/resources.py` (`ResourceGuard`, levels normal/caution/critical, hysteresis,
  monitoring-failure handling); integrated before planner calls in `AgentTaskManager` and between
  cases in `scripts/phase2_2_evaluation.py` (stops safely, keeps the checkpoint).
- R6: `tests/unit/test_clarification_multilingual.py` (10 tests).
- R10: `tests/unit/test_phase2_3_stability.py` (low-memory warning in the UI; 8-cycle bounded
  stability run with task cleanup).
- R9: `docs/phase2_3_independent_dataset_v2.json` - 120 synthetic cases (40 EN / 40 HI / 40
  Hinglish), no request text reused from the earlier three datasets, expectations frozen and
  validated offline before the first live run
  (`tests/unit/test_completion_validation_dataset.py`).

## Outstanding defects

- Planner accuracy on unseen wording (UW-001/002/003) remains a model limitation.
- Hinglish `band` ambiguity (UW-008) documented, not changed.
- Manual GUI checklist not performed.

## Active blockers

- None technical. Live evaluation needs exclusive inference; runs are sequential.

## Recovery instructions

1. `git status --short` (never reset/clean/stash).
2. `.\.venv\Scripts\python.exe -m pytest -q`
3. Compare against the latest snapshot manifest in `snapshots/`.
4. Resume at the first milestone whose evidence is missing.
