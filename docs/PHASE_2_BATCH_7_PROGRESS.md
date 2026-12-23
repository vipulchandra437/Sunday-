# PHASE 2 BATCH 7 - PROGRESS CHECKPOINT

| Field | Value |
|---|---|
| Batch | 7A - complete-request intelligence and plan validation |
| Status | **PARTIAL** - baseline verified; no new implementation completed in this pass |
| Local HEAD at start | `6724b15` (remote reported `c94c1c0`; the local branch is ahead by the Batch 6C documentation commit) |
| Baseline | **817 passed** in three consecutive runs; evaluator 2.2.4 |
| Working tree | clean at start |

## Existing protections (already in the codebase and covered by tests)

- Bidirectional semantic validation: every explicitly requested operation must appear (missing step -> `incomplete`), and every planned step must be justified (extra/unrelated step -> `invalid`). `src/sunday/core/semantic_validator.py`.
- Target grounding: invented or generic note titles, file paths and search queries are rejected; a typed `$ref` is accepted only when it names an earlier step's real output field and a current-tool argument.
- Restrictions: explicit prohibitions are recorded and independently enforced (SEC-001).
- Repeated operations: requirements are matched with multiplicity, so two distinct operations of the same type remain distinct.
- Bounded repair: at most one corrected planner call; the repaired plan is fully re-validated.
- Pre-execution validation and static note preflight: incomplete or invalid plans never start (EXEC-001).
- Regression tests: `tests/unit/test_phase2_3_milestones.py`, `test_phase2_2_safety_justification.py`, `test_batch1_preexecution_validation.py`.

## Scenarios A-F from the task

| Scenario | Expected | Existing evidence |
|---|---|---|
| A missing requested operation | no execution | covered by requirement extraction + incomplete-plan tests |
| B unrequested extra operation | rejected | covered by justification tests |
| C wrong target/argument | rejected | covered by grounding and exact-argument tests |
| D wrong order | rejected | covered by ordering tests and plan comparison |
| E repeated operations | both distinct | covered by multiplicity matching |
| F missing information | nothing executes | covered by pre-execution validation and clarification tests |

No **confirmed remaining deficiency** was reproduced in this pass, so no failing-first test was added and no production code was changed.

## Remaining work

- Reproduce each scenario with scripted providers against the real task manager and record any confirmed gap.
- Implement only confirmed corrections.
- Multilingual regression and the full-suite run after changes.
- Batch 7E owns the repeated final validation.

## Recovery instructions

1. Read `AGENTS.md` and this file.
2. `.\.venv\Scripts\python.exe -m pytest -q` (expect the 817 baseline).
3. Continue from the scenario reproduction above.

## 7A focused verification (2026-12-23)

Probe through the real AgentTaskManager with scripted providers:

| Scenario | Result |
|---|---|
| A missing operation | rejected, 0 executor calls, notes unchanged |
| B extra operation | rejected, 0 executor calls |
| C wrong target | not reproducible through the deterministic route (Calculator opened correctly); model-path mismatch is covered by existing semantic tests |
| D wrong order | deterministic ordering rewrite opened Calculator then Notepad in the requested order; the scripted reversed plan was not used |
| E repeated operations | both opened, 2 executor calls |
| F missing argument | rejected, 0 executor calls, nothing opened |

No production defect was confirmed, so no source change was made. C and D need planner-routed requests (not deterministic ones) for a model-path probe.


## 7A model-path probes (2026-12-23)

- tests/unit/test_batch7a_plan_validation.py added (3 tests): wrong target on the model path rejected (Notepad never opened), wrong order rejected (nothing executed), correct order executes.
- Full suite: **820 passed**, 0 failed, 0 skipped; pip, ruff and format clean.
- No production defect was confirmed in any A-F scenario, so no source change was made.


## 7B same-family compound safety (2026-12-23)

- Confirmed defect: compound detection counted operation families, so two operations of one family (e.g. two note reads with one missing title) were treated as single-operation and a follow-up could resolve into a fragment.
- Correction: `_compound_pending` now counts active clauses (each clause carrying an operation cue counts as one instance) in addition to families; `_clause_is_active` reuses the multilingual app recognition.
- Tests: `test_same_family_compound_does_not_resolve_a_fragment` (English and Hinglish) - the follow-up now produces no plan and an explicit restatement request.
- Full suite: **822 passed**, 0 failed, 0 skipped; pip, ruff and format clean.
- No model or dataset change; no live inference.


## 7B-2A requirement merge correction (2026-12-23)

- Confirmed root cause: `_merge_requirements` dropped every coarse requirement when any deterministic requirement shared its kind, and collapsed repeated identical requirements.
- Correction: one-to-one instance reconciliation with target correspondence - a deterministic operation accounts for at most one coarse requirement; unmatched coarse instances (including repeats) are preserved.
- Required-operation count for `Read my note shopping and read my note ideas.`: 1 before, 2 after.
- Executor calls: 1 before, 0 after (the incomplete one-step plan is rejected).
- New tests: the restored end-to-end regression plus `test_merge_requirements_reconciles_one_to_one` (5 merge cases).
- Full suite: **828 passed**, 0 failed, 0 skipped; pip, ruff and format clean.
- Remaining: possessive-title extraction, other operation families, explicit repetition, three consecutive runs.


Final verified run after the clause-scoped fix: **828 passed**, 0 failed, 0 skipped; ruff and format clean. The read-cue count is per note clause with file tokens stripped, so a filename such as docs/notes.md is not a second note read.


## 7B-4A test isolation (2026-12-23)

- Root cause confirmed: offline tests inherited the real-memory ResourceGuard; the approval test flips to FAILED when available RAM is below the 1.5 GiB critical threshold (measured: passed at 1.65/1.66 GB caution, failed at 1.44/1.45 GB critical).
- Correction: an autouse fixture in tests/conftest.py injects a deterministic healthy-memory guard for ordinary tests; dedicated ResourceGuard tests construct the class directly with their own readers, so threshold coverage is unchanged.
- Full suite: 846 collected, **841 passed**, only the 5 known repetition regressions fail; pip, ruff and format clean.
- The approval test passed 10/10 repeated runs after the correction.


## Batch 7B closure (2026-12-23)

- PASS OFFLINE within the tested scope: 846 tests passed (repeatedly; three consecutive runs before the final lint-only edits), repetition suite 9/9, ruff and format clean (102 files), pip clean.
- Root causes corrected: requirement-merge multiplicity, possessive titles, repetition of parsed operations, live-RAM dependence of offline tests.
- OPEN: file/browser resource preflight, in-flight concurrency verification, operation-family executor coverage, residual preview privacy risk, live AI acceptance, manual GUI verification.
- Report: docs/PHASE_2_BATCH_7B_REPORT.md.

