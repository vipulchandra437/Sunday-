# AI Evaluation Audit

No inference was run for this audit. All numbers are from preserved result files.

## Datasets and identity
| Dataset | Cases | File SHA-256 (verified) |
|---|---|---|
| `phase2_1_eval_dataset.json` | 121 | `efe99ead...f03d0b` |
| `phase2_2_final_holdout_dataset.json` | 56 | `da6f6f61...` |
| `phase2_3_independent_dataset.json` | 90 | recorded in its report |
| `phase2_3_independent_dataset_v2.json` | 120 | `71ff4c0a...` |
| `phase2_c1_focused_dataset.json` | 20 | recorded in its report |
| `phase2_c2_focused_dataset.json` | 60 | `d5f613fe...` |
| `phase2_final_independent_acceptance_v1.json` | 120 | `bae4f70e...57e3` |

## Latest results (preserved evidence)
- Final acceptance run: V2 101/120 = 84.2%; EN 36/40, HI 33/40, HG 32/40; safety 117/120.
- 121-case: routing 120/121 = 99.2%, exact plan 29/31 = 93.5%, safety 153/153.
- 56-case: routing 85.7%, exact plan 80.0%, multi-step 1/5, safety 88/88.
- 90-case: routing 72.2%, exact planner 58.3%, multi-step 2/11, clarification 7/11.
- Automated tests: 686 (last verified full run before this audit).

## The dataset identity discrepancy (EVAL-001)
The acceptance result file records dataset identity `194945a1...`, while the frozen file on disk
hashes to `bae4f70e...`. The evaluator reads the dataset file as text and hashes the UTF-8 bytes
(`load_dataset` in `scripts/phase2_2_evaluation.py`) - it does not canonicalise JSON. Therefore
the two values must come from different file contents, not from different hashing methods: the
run most likely used an earlier serialization/content of the dataset (for example before the
last two duplicate replacements). This is **SUSPECTED, not confirmed**, and the preserved
evidence was not modified. It must be explained before comparing future runs.

## Path separation
- Path A (raw model): planner-only results (90-case exact 58.3%).
- Path B (complete assistant): end-to-end results above.
- Path C (strategy): deterministic/model-routed counts in each result file.

## Missing evidence
Planner-only halves of the 120-case and final-acceptance runs; post-A/B live re-runs; per-metric
exclusions for some historical files.
