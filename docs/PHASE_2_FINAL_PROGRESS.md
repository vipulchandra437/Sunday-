# SUNDAY - Phase 2 Final Progress Checkpoint

Recovery procedure: read `AGENTS.md`, then this file, verify the tree, resume from the earliest incomplete milestone.

| Milestone | Status | Evidence |
|---|---|---|
| M0 Project verification and recovery | PASS | `snapshots/phase2_final_prechange_20261221_2138/` (149 files, 0 mismatches); baseline 504 tests |
| M1 Resume interrupted evaluation | PARTIAL | 90-case complete; 120-case 59/120 (resource guard); planner-only half of 120 NOT_RUN |
| M2 Outstanding issue reconciliation | PASS | `docs/PHASE_2_FINAL_ISSUES.md` |
| M3 Evaluation architecture separation | PASS | `--mode planner-only` = Path A (direct model), `--mode end-to-end` = Path B (complete system); production code has no benchmark awareness |
| M4 Deterministic multi-command planning | PARTIAL | Requirement extraction and bilateral validation exist; no deterministic promotion (documented architectural decision) |
| M5 Argument and dependency validation | PASS (offline) | Value guard; `$ref` must be an output field and a current-tool argument |
| M6 Clarification and multilingual intelligence | PASS | `band` ambiguity guard + 15 multilingual tests |
| M7 Ollama planning optimization | PARTIAL | Prompt/tool/schema/seed work already in the tree; no new change this round |
| M8 Resource protection and latency recovery | PASS | `ResourceGuard` integrated; 175.9 s outlier = one repair under CPU load, not a timeout |
| M9 Security hardening | PASS (offline) | 31+ security tests; no real tools |
| M10 Engineering debt and regression | PASS | 515 tests pass; script lint debt documented; Tk workaround kept |
| M11 Full regression evaluation | PARTIAL | 121 and 56 complete; 90 complete; 120 partial - see the final report |
| M12 Fresh independent evaluation | PARTIAL | `docs/phase2_3_independent_dataset_v2.json` frozen (`71ff4c0a...65d5f`); live run 59/120 |
| M13 GUI and stability | PASS (automated) | 35 Tk tests incl. low-memory warning and 8-cycle stability; manual checklist NOT_RUN |
| M14 Documentation and verdict | PASS | `docs/PHASE_2_CLOSURE_REPORT.md`, this file, final report |

## Known blockers

- Available RAM repeatedly falls below 1.5 GiB while the model is loaded and other desktop apps run; the ResourceGuard pauses live runs. Checkpoints are compatible and resumable.
- Manual GUI verification needs the user.

## Next exact action

Resume the 120-case run and its planner-only half when free RAM is comfortably above 1.5 GiB:

```powershell
$eval="$env:LOCALAPPDATA\SUNDAY\eval\completion"
.\.venv\Scripts\python.exe scripts\phase2_2_evaluation.py --provider ollama --model llama3.2:latest --mode full --dataset docs\phase2_3_independent_dataset_v2.json --checkpoint "$eval\r9_120.jsonl" --out "$eval\r9_120.json" --resume
```
