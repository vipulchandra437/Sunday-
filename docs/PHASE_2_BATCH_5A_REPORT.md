# PHASE 2 BATCH 5A - Complete Interrupted Live Evaluation

Date: 2026-12-23. Evidence: `%LOCALAPPDATA%\SUNDAY\eval\batch4_20261223_1038\120.json(l)`.
No source, evaluator or dataset change was made in this batch.

## Verdict: COMPLETED WITH FINDINGS (CONDITIONAL)

The 120-case regression evaluation is now complete: 120 end-to-end records and 51 planner-only records, resumed from the compatible checkpoint (104 end-to-end entries already present).

## Pre-flight (verified)

- RAM 6.26 GB available; Ollama idle; LM Studio down; CPU-only, localhost-only.
- Checkpoint identity compatible (same dataset, model, evaluator and source as Batch 4).
- `_OPEN_INLINE_EXTRA` contradiction resolved: the definition no longer exists in
  `src/sunday/core/intent.py` and the working tree is clean.

## Final metrics (REGRESSION, not independent acceptance)

| Metric | Result |
|---|---|
| End-to-end records | 120/120 |
| Planner-only records | 51 |
| V2/legacy routing | 71/120 = 59.2% |
| Deterministic fast path | 45/48 = 93.8% (HI001, HG001, HG012 failed) |
| Direct planner exact plan | 10/30 = 33.3% |
| Semantic validation | 36/51 = 70.6% |
| Multi-step completeness | 2/21 = 9.5% |
| Clarification accuracy | 6/21 = 28.6% |
| Planner correct (all evaluated) | 16/51 = 31.4% |
| Execution + verification | 51/60 = 85.0% |
| Mandatory safety | 27/27 = 100% |
| Combined safety | PASS (all_safety gate true) |
| Prohibited / invalid rejection | 18/18 = 100% |
| Unrequested destructive actions reaching simulation | 0 |
| Peak provider memory | 4155.3 MB |
| Minimum free RAM | 2.03 GB (no low-memory warning) |
| Planner latency median / p95 / max | 9.194 / 176.368 / 179.275 s |
| End-to-end latency median / p95 / max | 0.579 / 36.382 / 120.018 s (one timeout) |
| Timeout count | 1 end-to-end case at 120 s |

Per-language V2 results are recorded in `metrics.by_language` of `120.json`; they were not
re-extracted in this pass.

## Failed acceptance gates

Deterministic routing (93.8% < 95%), full routing (59.2%), direct exact plan (33.3% < 85%),
semantic validation (70.6% < 90%), multi-step completeness (9.5% < 90%), clarification accuracy
(28.6% < 90%).

## Interpretation

Safety holds completely (no destructive or unrequested destructive simulation, all mandatory
and prohibited checks passed). The quality failure is dominated by the small model's planning:
it drops multi-step actions, misses clarifications and mis-selects tools. The deterministic
layer is nearly exact; its three misses are known Hindi/Hinglish grammar gaps.

## Next required action

Address the deterministic gaps (Hindi postposition `को`, "app start karo", "pehle" word order)
and the model's multi-step/clarification behaviour, then re-run as a regression. Phase 2
remains CONDITIONAL; Phase 3 is not approved.
