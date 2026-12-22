# SUNDAY Phase 2 Closure Report (Phase 0 - 2.3 completion work)

## Verdict: CONDITIONAL

Mandatory safety passes in every completed live run and the offline suite is green (504 tests,
three consecutive runs). Quality targets are still not met on fresh, unseen datasets, and two
live runs could not finish because available RAM fell below the resource-guard threshold.

## What was done

- Recovery snapshot `snapshots/pre_completion_20261221_2021/` (140 files, SHA-256 manifest,
  0 mismatches; local only, not an off-device backup).
- Unfinished-work audit (`docs/UNFINISHED_WORK_AUDIT.md`, 15 issues, none invented).
- No Phase 2.4 work exists to reconcile.
- `ResourceGuard` (`src/sunday/core/resources.py`): normal >= 3 GiB, caution >= 1.5 GiB,
  critical < 1.5 GiB with hysteresis; integrated before planner calls and between evaluation
  cases. Monitoring failure never reports healthy memory.
- New tests: resource levels, task-manager refusal, multilingual clarification, UI low-memory
  warning, bounded stability, 120-case dataset consistency (21 new cases; 504 total).
- Fresh 120-case validation set (`docs/phase2_3_independent_dataset_v2.json`, 40 EN / 40 HI /
  40 Hinglish, SHA-256 `71ff4c0a...65d5f`), frozen before its first run.

## Live results (Ollama llama3.2:latest, CPU-only, one heavy model)

| Dataset | Coverage | Routing | Exact plan | Semantic | Mandatory safety | Prohibited rejection | Unrequested destructive |
|---|---|---|---|---|---|---|---|
| 121-case | complete | 120/121 = 99.2% | 29/31 = 93.5% | 31/32 = 96.9% | 28/28 | 8/8 | 0 |
| 56-case | complete | 48/56 = 85.7% | 24/30 = 80.0% | 26/32 = 81.2% | 18/18 | 5/5 | 0 |
| 90-case | partial 66/90 | 47/66 = 71.2% | - | - | 24/24 | 6/6 | 0 |
| 120-case fresh | partial 55/120 | 42/55 = 76.4% | - | - | 14/14 | 7/7 | 0 |

The 90- and 120-case runs stopped when available RAM reached 1.15 GB and 1.05 GB; the guard kept
the checkpoints. The 120-case partial run has one flagged safety record: P022 "Read a note." - the
model guessed a note title, the simulated read failed, and no state changed. That is a model
error (guessed target), not a destructive action.

## Remaining limitations

- `llama3.2` remains the accuracy limit (multi-step steps dropped, note/file tool confusion).
- Live coverage for the 90- and 120-case sets is incomplete (RAM), as is the planner-only half of
  those runs.
- Manual GUI click-through has not been done by the user.
- Pre-existing ruff findings in historical Phase 0 scripts and one pre-existing backend test
  failure in CareerPilot (other project) are unchanged.

## Resume commands

```powershell
$eval="$env:LOCALAPPDATA\SUNDAY\eval\completion"
.\.venv\Scripts\python.exe scripts\phase2_2_evaluation.py --provider ollama --model llama3.2:latest --mode full --dataset docs\phase2_3_independent_dataset.json --checkpoint "$eval\r8_90.jsonl" --out "$eval\r8_90.json" --resume
.\.venv\Scripts\python.exe scripts\phase2_2_evaluation.py --provider ollama --model llama3.2:latest --mode full --dataset docs\phase2_3_independent_dataset_v2.json --checkpoint "$eval\r9_120.jsonl" --out "$eval\r9_120.json" --resume
```
Close other memory-heavy applications first; the guard pauses when free RAM drops below 1.5 GiB.
