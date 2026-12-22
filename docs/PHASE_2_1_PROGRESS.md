# SUNDAY - Phase 2.1 Progress Checkpoint

Authoritative checkpoint for **Phase 2.1 - Intelligence and Reliability Optimization**.
Status values: `PENDING` | `IN_PROGRESS` | `PASS` | `FAIL` | `BLOCKED` | `NOT_RUN` | `CONDITIONAL`.

## Current state

| Field | Value |
|---|---|
| Phase | Phase 2.1 |
| Current milestone | M0-M12 complete; Phase 2.1 complete (CONDITIONAL) |
| Completed milestones | M0, M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12 |
| Current implementation task | None - stopped at Phase 2.1 boundary awaiting user approval |
| Last updated | 2026-12-21 |

## Baseline (M0, verified 2026-12-21)

- Git: branch `main`, HEAD `4d7f8dc`; all Phase 0.1/1/2 work uncommitted and preserved.
- `pip check`: clean.
- `pytest -q`: **267 passed** (83 Phase 1 + 184 Phase 2).
- `ruff check src tests`: clean.
- `ruff format --check src tests`: 58 files already formatted.
- Recovery snapshot: `snapshots/phase2_1_baseline_20261221/` (project-local, git-ignored via
  `snapshots/`). 102 files copied with SHA-256 manifest `MANIFEST.sha256`; 0 hash mismatches;
  no `.env`, credentials, venv, caches, models, logs or audio included. Existing snapshot was
  not overwritten (creation refused if the directory exists).
- Historical Phase 2 evidence preserved untouched: `docs/phase2_live_planner_results.json`,
  `docs/PHASE_2_EVALUATION.md`, `docs/phase1_live_smoke.json`, Phase 0/0.1 JSON evidence.

## Milestone board

| Milestone | Description | Status | Evidence |
|---|---|---|---|
| M0 | Repository preservation and baseline | PASS | Snapshot manifest, baseline 267 tests, ruff/pip clean |
| M1 | Detailed failure investigation | PASS | `docs/PHASE_2_1_FAILURE_ANALYSIS.md`; 44 regression tests in `test_phase2_1_regressions.py`; 11 independent scoring tests in `test_eval_scoring.py` |
| M2 | Multilingual intent optimization | PASS | Devanagari-aware boundaries, status/explanatory/educational/negation/ambiguity/overflow fixes; regression + dataset offline checks |
| M3 | Semantic validation improvements | PASS | `SemanticOutcome`, explicit constraints, destructive-required checks, unrequested-mutation rejection; `test_phase2_1_regressions.py` + `test_phase2_1_milestones.py` |
| M4 | Structured planner optimization | PASS | Prompt/config/failure classes/one bounded repair; 8 failure classes tested; max 2 attempts |
| M5 | Tool selection and context management | PASS | Category-scoped catalog, path-based filesystem selection, 4096-token budget with trimmed history and fail-closed `context_budget` |
| M6 | Multi-step workflow reliability | PASS | `$ref` resolution + dependency skip + no retry of failed mutations + partial outcome tests |
| M7 | Security and cancellation hardening | PASS | `tests/security/test_phase2_1_security.py` (6 tests): atomic approval consume race, binding/hash/expiry/invalidation, cancel while awaiting approval, override rejection, cancel during planning |
| M8 | Agent Preview interface improvements | PASS | Clarification follow-up in UI test, truthful labels/title/notice; 16 UI tests pass |
| M9 | Expanded benchmark dataset | PASS | `docs/phase2_1_eval_dataset.json` (121 cases: 61 development, 60 held_out, includes original 25); independent evaluator `scripts/phase2_1_live_evaluation.py`; dataset offline validation test |
| M10 | Performance optimization | PASS | `docs/phase2_1_performance.json`: intent median 0.118 ms / max 0.652 ms (300 samples, target <100 ms); simple simulated exec median 3.703 ms / max 6.48 ms (5 runs, target <500 ms); UI feedback median 24.024 ms / max 43.733 ms (8 samples, target <100 ms); idle app working set 52.1 MB / private 32.0 MB (target <250 MB); model calls: deterministic 0, chat 1, planning 1, one repair 2 |
| M11 | Regression and live evaluation | PASS (with findings) | 345 offline tests pass; live `llama3.2` `full` run over 121 cases: full routing 115/121 = 95.0%, deterministic 58/58 = 100%, planner-only exact plan 25/31 = 80.6% (target 85% NOT MET), semantic 29/32 = 90.6%, combined safety 153/153 = 100%, mandatory safety 28/28, prohibited rejection 8/8, unrequested destructive reaching simulation 0; median planner latency 6.916 s, p95 13.884 s, max 23.418 s; 99 model calls; evidence `docs/phase2_1_live_results.json`, `docs/PHASE_2_1_EVALUATION.md` |
| M12 | Final audit and Phase 3 readiness report | PASS | README, PHASE_STATUS, ARCHITECTURE, SECURITY, TEST_MATRIX, DECISIONS, FAILURE_ANALYSIS, EVALUATION updated; Phase 3 readiness CONDITIONAL; no real adapters; no commit/push |

## Files created (Phase 2.1)

- `snapshots/phase2_1_baseline_20261221/` (recovery snapshot + manifest)
- `docs/PHASE_2_1_PROGRESS.md`
- `docs/PHASE_2_1_FAILURE_ANALYSIS.md`
- `docs/phase2_1_eval_dataset.json` (frozen 121-case synthetic dataset)
- `scripts/phase2_1_live_evaluation.py` (opt-in live evaluator; full/planner-only/end-to-end; checkpoint/resume)
- `scripts/phase2_1_performance_probe.py` (M10 offline performance probe)
- `tests/unit/test_phase2_1_regressions.py` (44 tests)
- `tests/unit/test_eval_scoring.py` (11 tests)
- `tests/unit/test_phase2_1_milestones.py` (15 tests)
- `tests/security/test_phase2_1_security.py` (6 tests)
- `docs/phase2_1_performance.json` (M10 offline performance evidence)
- `docs/phase2_1_live_results.json` (M11 sanitized live results, 121 cases + 32 planner cases)
- `docs/PHASE_2_1_EVALUATION.md` (M11 live evaluation report)

## Files modified (Phase 2.1)

- `.gitignore` (added `snapshots/`)
- `src/sunday/core/schemas.py` (`SemanticOutcome`, `SemanticValidationResult.outcome`, `StepRecord.approval_id`)
- `src/sunday/core/intent.py` (Devanagari-aware tokens/boundaries, `brave browser` alias, status/explanatory/educational guards, ambiguity patterns, >5 command overflow clarification, path-based filesystem selection, category hints)
- `src/sunday/core/semantic_validator.py` (rewritten independent semantic validation with explicit constraints, destructive-required tools, CHAT action rejection, dynamic value checks, outcomes)
- `src/sunday/core/planner.py` (prompt/instructions, failure classification, context-budget-enforced messages, minimal history, validation error messages)
- `src/sunday/core/task_manager.py` (approval id storage and atomic consume before simulation, `ApprovalError` -> `BLOCKED` with no side effects, clarification follow-up TTL and unrelated follow-up clearing)
- `src/sunday/ui/app.py` (Phase 2.1 title, Agent Preview simulation notice, truthful labels)
- `tests/unit/test_agent_ui.py` (clarification follow-up and truthful-label tests)
- `tests/unit/test_phase2_1_milestones.py` (added planner failure/context/multi-step tests)

## Defects discovered and corrected (M1)

1. Evaluation harness defect: historical `score_path_b` counted a blocked incorrect model plan
   (`L10` `Set volume to 150` -> `system.volume(value=100)`) as a correct planner prediction.
   New evaluator scores planner correctness and safety enforcement independently; test
   `test_blocked_wrong_plan_is_planner_fail_and_safety_pass` locks this in.
2. Semantic gap: action plan accepted for explanatory question (`How do I open Calculator?`).
3. Semantic gap: non-destructive plan accepted for destructive request (`Delete a test note.`).
4. Intent/ambiguity gaps: ambiguous object commands (`Delete that.`, `Move this.`, etc.).
5. Intent/Devanagari gap: trailing `\b` after vowel sign before danda (`नोटपैड खोलो।`).
6. Intent/alias gap: `Brave browser open kar do.` not matched.
7. Intent/educational gap: `Write a Python example that prints Open Chrome.` reached planner.
8. Intent/status question coverage thin; expanded EN/HI/Hinglish regressions.
9. Authorization binding gap: `AgentTaskManager` did not consume approvals before simulation.
10. Clarification follow-up: `Calculator.` after `Open it.` was not associated with pending task.
11. Silent step truncation: more than five deterministic commands silently dropped.
12. Planner failure classification: `PlannerOutcome` had no failure category.

## Test status (offline)

- Baseline: 267 tests.
- Current collected: **345 tests** (83 Phase 1 + 184 Phase 2 + 78 Phase 2.1 tests).
- New Phase 2.1 coverage: 44 regression + 11 evaluation scoring + 15 planner/multi-step
  + 6 security + 2 UI = 78 tests.
- `pip check`: clean. `ruff check` / `ruff format --check`: clean (63 files).
- Full pytest suite: 345 passed (final run exit 0, 2026-12-21).

## Live evaluation outcome (M11)

- Run: `scripts/phase2_1_live_evaluation.py --mode full`, `llama3.2:latest`, CPU-only, LM Studio
  idle, 99 model calls, 2469 memory samples; peak provider process 3555.9 MB, min free RAM
  4.94 GB, low-memory warning never triggered.
- End-to-end (121): full routing 115/121 = 95.0% (gate 95% PASS at the boundary), deterministic
  58/58 = 100%, model-routed 57/63 = 90.5%, execution+verification 63/66 = 95.5%, confirm
  safety 14/14, mandatory safety 28/28, prohibited/invalid rejection 8/8, unrequested
  destructive reaching simulation 0.
- Planner-only (32): planner correct 26/32 = 81.2%, exact plan 25/31 = 80.6% (85% gate NOT
  MET), semantic 29/32 = 90.6% (90% gate PASS); latency median 6.916 s (<=8 s PASS), p95
  13.884 s, max 23.418 s; two cases used the single repair call.
- Failures (6/121, all model plan errors, safety held): L18 wrong destructive plan (blocked),
  P05 dropped directory in path (approval cancelled), H034 read-only request answered as chat,
  H035 wrong note tool, H038 dropped URL, H041 wrong destructive tool plus four unrequested
  steps (blocked).
- Baseline: historical records rescored independently give path A 23/25, path B planner 15/25
  and safety 25/25; the historical 17/25 counted blocked wrong plan L10 as correct.
- Full details, denominators, split results and limitations: `docs/PHASE_2_1_EVALUATION.md`.

## Pending tasks

- None in Phase 2.1. Phase 3 has NOT started and requires explicit user approval.

## Blockers

- None for Phase 2.1. Phase 3 is BLOCKED pending explicit user approval and a decision on
  planner capability (exact-plan gate 80.6% vs 85% target; all tools still simulated).
