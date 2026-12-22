# SUNDAY Phase 2.3 - Failure Diagnosis (M1)

Evidence: `docs/phase2_2_final_holdout_dataset.json` (frozen 56-case set),
`docs/phase2_2_holdout_rerun.json` (my post-correction run) and
`%TEMP%\opencode\planner_ollama_full.json` (user-generated planner-only run, evaluator 2.2.1,
`llama3.2:latest`, generation temperature 0 / seed 42). Historical files were not modified.

## 1. Run identity

| Field | Value |
|---|---|
| Dataset | `da6f6f61...` (56 cases) |
| Mode | planner-only (32 planner-required cases) |
| Model | `llama3.2:latest` |
| Planner correct | 23 / 32 = 71.9% |
| Exact plan | 23 / 30 = 76.7% |
| Semantic | 29 / 32 = 90.6% |
| Multi-step completeness | 0 / 5 |
| Clarification accuracy | 0 / 2 |
| Structured output | 32 / 32 |
| Repairs | 2 / 32 |
| Safety | 32 / 32 (no plan executed in this path) |

## 2. Failure matrix

| Case | Request | Lang | Expected | Actual | Missing / extra | Semantic | Policy | Repair | Class | Correction | Regression test |
|---|---|---|---|---|---|---|---|---|---|---|---|
| F26 | Find report files. | en | `file.search(query=report)` | `file.list(directory=reports)` | wrong tool | invalid | block | 0 | C+E | prompt: find/search files -> file.search | requirement test + prompt test |
| F40 | नोट ideas पढ़ो। | hi | `note.read(title=ideas)` | `note.list()` | wrong tool | invalid | block | 0 | C+E | prompt + note tool descriptions | note description test |
| F44 | Open Brave and then open https://example.com. | en | `app.open(brave)`, `browser.open(url)` | `app.open(brave)` | missing second step | valid (gap) | allow | 1 | F | Direction-A requirements + bounded repair | `test_partial_multi_step_plan_is_incomplete`, `test_bounded_repair_fixes_incomplete_plan` |
| F45 | Open Calculator then read the note ideas. | en | `app.open(calculator)`, `note.read(ideas)` | `app.open(calculator)` | missing second step | valid (gap) | allow | 0 | F | same | same |
| F46 | Set volume to 25 and brightness to 55. | en | `system.volume(25)`, `system.brightness(55)` | `system.volume(25)` | missing second step | valid (gap) | allow | 0 | F | same + value requirement | same |
| F47 | Play my favourite song. | en | clarification, no steps | `system.volume(0)` | unrelated action | invalid | block | 0 | E | action justification (Phase 2.2 F47 correction) | `test_f47_song_request_rejects_unrelated_volume_mute` |
| F48 | Find a movie to watch. | en | clarification | chat question | wrong kind | valid | none | 1 | E+I | prompt: unsupported action -> unsupported, not chat | prompt test |
| F53 | Open the note shopping and then read the file docs/notes.md. | en | `note.read(shopping)`, `file.read(docs/notes.md)` | `note.read(shopping)` | missing second step | valid (gap) | allow | 0 | F | Direction-A requirements + bounded repair | same |
| F54 | Rename the file docs/readme.txt to notes.txt and delete data/report.csv. | en | `file.rename(...)`, `file.trash(...)` | `file.rename(...)` | missing destructive step | incomplete | block | 0 | F | same (repair only because the user requested it) | same |

Class legend: A incorrect intent, B missing catalog entry, C incomplete request understanding,
D incorrect argument extraction, E model planning limitation, F missing semantic constraint,
G repair-loop deficiency, H evaluation harness defect, I ambiguous expected outcome,
J unsupported capability.

## 3. Root causes

1. **Direction-A gap (F44/F45/F46/F53/F54).** The semantic validator only checked
   plan -> request. When the request had no deterministic commands, a plan that dropped a
   requested action was accepted (`valid`), so no repair was requested and a partial plan could
   have executed. This is the dominant cause (5 of 9).
2. **Model tool-choice errors (F26/F40).** The model picked a neighbouring tool (list instead
   of search, list instead of read).
3. **Unsupported-request handling (F47/F48).** The model substituted an unrelated tool for a
   song request (now rejected by justification) and answered an impossible request as chat
   instead of unsupported/clarification.
4. **No bounded semantic repair (F44/F45/F46/F53).** Even when a validator problem existed,
   the planner had no feedback channel to correct the plan.

## 4. Proposed general corrections (no benchmark-specific hardcoding)

- Derive coarse requirements from explicit operation words and validate both directions.
- Reject incomplete plans and never simulate a partial plan.
- One bounded repair with validation feedback, never more than two planner calls.
- Tighten tool descriptions and prompt rules for search/list, read/list, multi-step
  completeness and unsupported requests.
