# PHASE 2 BATCH 5B - REPORT

## Verdict: PASS (OFFLINE)

Three confirmed multilingual parser defects were corrected with general grammatical rules,
dedicated regression tests and three consecutive green full-suite runs.

## Corrections

| Case | Before | After | Rule |
|---|---|---|---|
| HI001 | "नोटपैड को खोलो।" not parsed (postposition `को` before the verb) | app.open(notepad) | `_OPEN_INLINE_HINDI` |
| HG001 | "Calculator app start karo." not parsed (app-start order) | app.open(calculator) | `_OPEN_APP_START` |
| HG012 | "Notepad pehle kholo phir Calculator." lost the second action | notepad then calculator | `_OPEN_PEHLE` + shared-verb propagation |

All three are reusable patterns in `src/sunday/core/intent.py`; no benchmark sentence or case id
appears in production code.

## Regression tests

`tests/unit/test_batch5b_multilingual_parser.py` (15 tests): Hindi postposition (3 apps + Latin
`ko`), app-start order (3 apps), `pehle/phir` sequencing in both orders plus Hindi, negation,
quoted command inertness, ordinary conversation, unsupported target.

## Final validation (three consecutive runs)

| Run | Tests | Failures | Errors | Skipped | Exit | Duration |
|---|---|---|---|---|---|---|
| 1 | 777 | 0 | 0 | 0 | 0 | 23.4 s |
| 2 | 777 | 0 | 0 | 0 | 0 | 23.4 s |
| 3 | 777 | 0 | 0 | 0 | 0 | 23.5 s |

`pip check`: no broken requirements. `ruff check src tests`: clean. `ruff format --check src
tests`: clean. Baseline 762 tests are all preserved; 15 were added.

## Security

No semantic, policy, approval, grounding or restriction code changed. Opens still pass through
schema -> semantic -> policy -> approval -> simulation -> verification. Negated applications are
not opened, quoted commands stay inert and unknown targets remain unresolved.

## Remaining limitations

- Live accuracy after these corrections has not been measured; offline tests do not prove
  live-model accuracy.
- The 120-case regression still shows the model's multi-step and clarification weaknesses.
- Phase 2 remains CONDITIONAL.
