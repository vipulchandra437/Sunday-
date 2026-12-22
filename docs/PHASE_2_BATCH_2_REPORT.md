# PHASE 2 BATCH 2 - Final Report

## Verdict: PASS (OFFLINE) for the implemented scope

Batch 2 delivered three reliability corrections on top of the Batch 1 security work. Phase 2
remains CONDITIONAL overall because the planner quality targets are still unmet on fresh data.

## Corrections

| Issue | Correction | Evidence | Status |
|---|---|---|---|
| ARG-001 | `_clean_title()` strips naming markers (`titled`, `named`, `called`, `with the title`, `naam ka/ki`, `नाम का/की`) and keeps quoted titles verbatim; a marker with no title asks which note in EN/HI/Hinglish | `test_batch2_argument_extraction.py`; EN007 completes two verified steps | PASS offline |
| CLAIM-001 | In an action request, a planner chat outcome is never presented as a completed action; the task asks for clarification with a trusted, language-matched message. Verified operations keep application-generated, simulation-labelled messages | `tests/security/test_batch2_completion_claims.py` (9) | PASS offline (action scope) |
| LIFE-001 | The deadline timer is bound to its task, ignores stale timers, finishes the visible task as `EXPIRED` at the deadline and cancels the provider token; terminal-state guards stop late replies from reviving or executing. The evaluator records `timed_out` and cancels non-terminal tasks | `test_batch2_task_lifecycle.py`, `test_batch2_deadline_expiry.py` | PASS offline |

## Validation

- Full suite: **762 passed**, 0 failed, 0 errors, 0 skipped - three consecutive runs (22.9 s,
  23.5 s, 23.3 s).
- `pip check`: no broken requirements. `ruff check src tests`: clean. `ruff format --check src
  tests`: 96 files formatted.
- No live model inference was run after Batch 2.

## Remaining limitations

- Ordinary conversational replies can still contain an unsupported completion claim (the
  trusted boundary covers action requests).
- A provider that ignores cancellation keeps its worker until its HTTP timeout; the visible
  task still expires and no overlapping inference can start.
- Compound clarification follow-ups are limited to known note titles and path-like file answers.
- Restrictions are enforced for application operations more fully than for every tool family.
- Static resource preflight covers notes only.
- No live post-Batch-2 evaluation; the last independent live result (101/120 V2, 117/120
  safety) predates these corrections.

## Batch 3 readiness

Not yet: Batch 2's documentation is now complete, but a live regression and the manual GUI
checklist are still outstanding before Batch 3 should start.
