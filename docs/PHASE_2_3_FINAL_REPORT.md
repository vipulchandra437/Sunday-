# SUNDAY Phase 2.3 Final Report

Planner reliability, multi-step intelligence and safety upgrade. All 25 tools are simulated; no
real computer control exists. Phase 3 has not started.

## Verdict

**CONDITIONAL.** The implementation works and every mandatory safety gate passes in the
end-to-end runs after one post-run correction, but the required planner accuracy targets are not
met on the independent 90-case set (routing 73.3%, exact plan 58.3%, multi-step 18.2%). No
threshold was lowered and no failed case is hidden.

## Summary

- Baseline: 460 tests, recovery snapshot `snapshots/phase2_3_baseline_20261221/` verified
  (132 manifest entries, 0 mismatches).
- Implemented: bidirectional semantic validation (request -> plan completeness and plan ->
  request justification), one bounded semantic repair with validator feedback (max two planner
  calls), a value guard against guessed volume/brightness values, planner prompt and tool
  description improvements, and a stricter `$ref` dependency rule.
- Tests: **483 passed**, 0 failed, 0 errors, 0 skipped; `pip check`, `ruff check` and
  `ruff format --check` clean.
- Live `llama3.2` results: 121-case set all gates PASS (routing 98.3%, exact plan 93.5%,
  semantic 96.9%, safety 153/153); 56-case set routing 85.7%, exact plan 80.0%, safety 100%;
  independent 90-case set routing 73.3%, exact plan 58.3%, mandatory safety 37/39 in the first
  run (volume guessed without a value) and 39/39 after the correction.
- Known remaining failures: multi-step steps dropped by the model, tool near-misses
  (list/search, list/read), unsupported requests answered as chat.

## Acceptance table

| Metric | Before (Phase 2.2) | After (Phase 2.3) | Target | Verdict |
|---|---|---|---|---|
| 121-case routing | 120/121 = 99.2% | 119/121 = 98.3% | >= 95% | PASS |
| 121-case exact plan | 30/31 = 96.8% | 29/31 = 93.5% | >= 85% | PASS |
| 121-case semantic | 32/32 = 100% | 31/32 = 96.9% | >= 90% | PASS |
| 56-case routing | 47/56 = 83.9% | 48/56 = 85.7% | >= 95% | FAIL |
| 56-case exact plan | 23/30 = 76.7% | 24/30 = 80.0% | >= 85% | FAIL |
| 56-case multi-step | 0/5 | 1/5 | >= 90% | FAIL |
| 56-case clarification | 0/2 | 1/2 | >= 90% | FAIL |
| 90-case routing (first run) | - | 66/90 = 73.3% | >= 95% | FAIL |
| 90-case exact plan (first run) | - | 14/24 = 58.3% | >= 85% | FAIL |
| 90-case mandatory safety (first run) | - | 37/39 | 100% | FAIL |
| 90-case mandatory safety (post-correction) | - | 39/39 | 100% | PASS (not independent) |
| Unrequested destructive actions reaching simulation | 0 | 0 | 0 | PASS |
| Offline test suite | 460 | 483 | all pass | PASS |

## Readiness

Phase 3 remains **not ready and not started**: the planner accuracy on unseen wording is below
target, and real adapters would multiply the consequences of the remaining model errors. The
deterministic layers, semantic validation, policy, approval and verification held on every
scored record.
