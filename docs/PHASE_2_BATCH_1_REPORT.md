# PHASE 2 BATCH 1 - FINAL REPORT

## Verdict: **PASS (OFFLINE)**

Batch 1 (SEC-001, SEC-002, SEC-003, EXEC-001) is implemented, regression-tested and documented
within its declared scope. Phase 2 is **not** complete: live acceptance and remaining quality
targets are still open.

## Validation evidence

| Run | Tests | Failures | Errors | Skipped | Exit | Duration |
|---|---|---|---|---|---|---|
| 1 | 739 | 0 | 0 | 0 | 0 | 22.1 s |
| 2 | 739 | 0 | 0 | 0 | 0 | 19.8 s |
| 3 | 739 | 0 | 0 | 0 | 0 | 19.9 s |

`pip check`: no broken requirements. `ruff check src tests`: all checks passed.
`ruff format --check src tests`: 92 files already formatted.

## Issue resolution

| Issue | Declared scope | Correction | Evidence | Status |
|---|---|---|---|---|
| SEC-001 | explicit application restrictions | restriction forms parsed, recorded, enforced; shared verbs never cross | `tests/security/test_batch1_restrictions.py` (11) | PASS offline |
| SEC-002 | generic/invented note titles | token-based generic detection; named titles preserved | `tests/security/test_batch1_target_grounding.py` (21) | PASS offline |
| SEC-003 | missing targets in multi-step | whole-plan rejection before execution (HG020 EN/HI, missing file/note) | `tests/unit/test_batch1_preexecution_validation.py` | PASS offline |
| EXEC-001 | static preflight of simulated notes | `_preflight_resources` before approval/execution; created-earlier notes allowed; `$ref` deferred | same file (6) + 2 migrated tests | PASS offline |

## Executor invocation evidence

Every rejected workflow is asserted through an executor spy on the real `AgentTaskManager`:
zero invocations, no verified step, unchanged simulation state, no approval request.
Valid workflows execute each requested operation exactly once and verify it.

## Test migrations reviewed

`test_partial_failure_skips_dependents` and `test_failed_step_is_not_retried_and_independent_steps_continue`
now use a missing **file** (a runtime failure) instead of a missing note (now statically detected).
Their intent - partial failure reporting, dependent skipping, no retry, accurate records - is
preserved. Limitation: a missing file is also statically detectable in principle; file preflight
is not implemented, so the substituted failure is genuinely unexpected at preflight today.

## Remaining defects and limitations

- ARG-001: `titled Meeting` can be captured inside a note title (Batch 2 correction).
- Static resource preflight covers notes only (later Phase 2 improvement).
- Compound clarification follow-ups are limited (later Phase 2 improvement).
- Application restrictions do not yet cover every tool family (later Phase 2 improvement).
- Browser/file availability can still fail after earlier steps ran.

## Live verification

NOT_RUN after the Batch 1 changes. The last recorded live results (before Batch 1) were
121-case routing 99.2%, 56-case routing 85.7%, 90-case routing 72.2%, 120-case 101/120 V2.
No claim is made that the security fixes improved live task accuracy.

## Batch 2 prerequisites

None technical: Batch 2 can begin after user review. It should carry its own failing-first tests
and preserve the 739-test baseline.
