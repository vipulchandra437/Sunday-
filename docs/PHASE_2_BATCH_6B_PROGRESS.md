# PHASE 2 BATCH 6B - PROGRESS CHECKPOINT

| Field | Value |
|---|---|
| Batch | 6B - clarification security and context reliability (Issues B and C) |
| Status | **PARTIAL** - both root causes corrected and verified; lifecycle/compound tests and the remaining documents are pending |
| Latest suite | **796 passed**, 0 failed, 0 errors, 0 skipped - three consecutive runs |
| Last commit | `5960de9` |
| Live evaluation | NOT RUN after these changes |

## Completed corrections

- **Issue B (file clarification opened an app):** `_path_like()` rejects path answers as application identifiers, and `file_pending` (derived from the original request) makes a pending file question resolve as a file read even when the answer is an app name ("Brave"). A genuine application clarification ("Calculator." after "Open it.") still opens the app.
- **Issue C (unrelated reply used as note title):** `_unrelated_answer()` recognizes questions and new commands in English, Hindi and Hinglish (question marks, question words, imperative verbs), clears the pending state and never creates a note. Explicitly quoted question-style titles remain valid, and a valid title preserves the original note content.
- **Tests:** `tests/unit/test_batch6b_clarification_security.py` (16 tests).

## Pending in this batch

- Lifecycle regressions: expired, cancelled, cross-session, repeated follow-up, unrelated-request clearing, valid answer executes exactly once.
- Compound requests ("Open Calculator and read a note.", "Open Brave and write a note saying buy milk."): confirm the complete workflow is preserved or the user is asked to restate, with no partial execution.
- `docs/PHASE_2_BATCH_6B_REPORT.md` and the `PHASE_STATUS`/`SECURITY`/`TEST_MATRIX` updates.

## Carried forward from Batch 6A

- In-flight concurrency verification (operation already mutating when the deadline fires) remains unproven; uncertain outcomes are reported and never retried.

## Remaining limitations

- The pending clarification is bound by the original request's operation family and session/expiry state, but the binding is heuristic (`file_pending`) rather than a stored explicit "missing argument" descriptor.
- No live re-evaluation.

## Next exact action

Add the lifecycle and compound-request tests, run three consecutive suites, then finish the Batch 6B documents.

## 6B-3 closure status (2026-12-23)

- Baseline: 806 passed (verified at the last full run), ruff/format/pip clean.
- Completed: 6B-1A operation binding, 6B-1B lifecycle regressions, 6B-2 compound fragment prevention and restatement request.
- NOT completed in 6B-3: Hindi/Hinglish compound assertions, non-app compound case, unrelated-request-while-pending, reply-after-restatement. A gap was noted by inspection: the compound guard's app cue is English-name based (calculator|notepad|brave), so a Hindi app name like '?????????' may not trigger it - this needs a failing-first test and a fix in 6B-4.
- Remaining limitations: full compound-workflow reconstruction deferred; in-flight concurrency verification open (from 6A); no live model evaluation; Phase 2 acceptance remains CONDITIONAL.


## Final validation (2026-12-23)

- Full suite: **811 passed** in three consecutive runs (0 failed, 0 skipped).
- pip check, ruff check and ruff format --check: clean (the E501 test string was split).
- Batch 6B: PASS OFFLINE within its tested scope. Report: docs/PHASE_2_BATCH_6B_REPORT.md.
- OPEN: same-family compound detection, in-flight concurrency verification, full compound-workflow reconstruction, live model acceptance.

