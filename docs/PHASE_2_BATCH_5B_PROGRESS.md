# PHASE 2 BATCH 5B - PROGRESS CHECKPOINT

| Field | Value |
|---|---|
| Batch | 5B - focused multilingual parser corrections |
| Status | HI001 PASS, HG001 PASS, HG012 PASS (offline), final three-run verification in progress |
| Baseline | 762 tests before the batch |
| Correction snapshot | `snapshots/` local recovery copies (git-ignored) |

## Completed

- HI001: `_OPEN_INLINE_HINDI` accepts the Devanagari postposition `को` before the verb
  ("नोटपैड को खोलो।" -> app.open(notepad)). Full suite stayed green.
- HG001: `_OPEN_APP_START` accepts `<app> app start|launch|open karo`
  ("Calculator app start karo." -> app.open(calculator)). Full suite stayed green.
- HG012: `_OPEN_PEHLE` accepts `<app> pehle kholo` ("Notepad pehle kholo phir Calculator."
  -> notepad then calculator, order preserved; reversed forms too).
- Regression tests: `tests/unit/test_batch5b_multilingual_parser.py` (15 tests: postposition,
  app-start order, pehle/phir order in EN/HI/Hinglish, negation, quoted command, conversation,
  unsupported target).

## All three corrections are general grammatical rules - no benchmark sentence or case id is
referenced in production code.

## Security

No policy, approval, grounding or restriction code was modified. Open commands go through the
same schema, semantic, policy, approval and verification layers. Quoted text stays inert; a
negated application is not opened; unknown targets are not resolved.

## Remaining

- Three consecutive full-suite counts (in progress).
- `docs/PHASE_2_BATCH_5B_REPORT.md` and the status/matrix updates.

## Next exact action

Collect the three run counts and finish the Batch 5B report.

## Final validation (2026-12-23)

- Three consecutive full-suite runs: **777 passed** each (0 failed, 0 skipped), 23.4 / 23.4 / 23.5 s.
- pip check, ruff check and ruff format --check clean.
- Verdict: PASS offline. Report: docs/PHASE_2_BATCH_5B_REPORT.md.

