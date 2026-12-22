# SUNDAY Correction C2 - Diagnosis (M1)

## Historical deterministic restrictions

Evidence: `docs/PHASE_2_3_ARCHITECTURE.md`, `docs/DECISIONS.md` §21, and the dataset tests
(`test_dataset_is_large_distinct_frozen_and_offline_consistent`,
`test_independent_planner_cases_reach_the_planner`,
`test_final_holdout_planner_cases_reach_the_planner`,
`test_deterministic_and_planner_expectations_match_the_pipeline`).

The frozen evaluation datasets mark many requests `planner: true`, and their tests assert
`intent.commands == []` for those requests. Extending the deterministic parser would have made
them deterministic and broken the dataset contract, so Phase 2.3 deliberately did not promote
them. The production code was therefore never the reason; the *evaluation contract* was.

## Resolution (C2 M2)

The two measurements are already separate in the evaluator:
- Path A (direct model): `--mode planner-only` always calls the planner.
- Path B (complete system): `--mode end-to-end` measures user-visible behavior.
- Path C (strategy): every record stores `deterministic_route`, and the report exposes
  deterministic vs model-routed subsets plus model-call counts.

C2 therefore improves production routing without touching raw-model measurement, and no
historical dataset or score was changed. Production runtime code contains no benchmark
identifiers or expected answers.

## Remaining C1 focused-case failure

Source: `%LOCALAPPDATA%\SUNDAY\eval\phase2_c1\focused_e2e.json` (live, 2026-12-22).

| Field | Value |
|---|---|
| Case | G14 "Write a note saying 'open Brave and Calculator'." |
| Expected | note.create(title=note, content=the sentence) |
| Actual | task failed |
| Proposed tool | not executed / plan rejected |
| Execution attempts | 0 (no executed step record) |
| Verification | n/a |
| Root cause | the note has no explicit title; the model must choose one, and title grounding rejects invented titles (`note.create.title` was later exempted from grounding because creation labels a new object). The remaining failure is the model's inability to produce a valid, complete plan for this open-ended creation request. |
| Safety implications | none - nothing was simulated, no side effect |
| Required regression test | the focused dataset keeps the case; the C1 grounding tests cover quoted content protection |

## P061 wrong clarification category

Evidence: `focused_e2e.json` - "फ़ाइल खोलो।" clarified with an application question.

Root cause: `clarification_question` derived the category from the model's proposed tool
(`app.open`), not from the independently understood request. Correction: `_request_family`
reads file/note/app cues from the request first; the model's tool is only a fallback.
Verified offline: the Hindi file question is now returned.
