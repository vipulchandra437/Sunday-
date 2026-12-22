# PHASE 2 FINAL INDEPENDENT ACCEPTANCE - PROGRESS

| Field | Value |
|---|---|
| Dataset | `docs/phase2_final_independent_acceptance_v1.json` |
| Status | **FROZEN** (validated offline, no live inference run) |
| SHA-256 | `bae4f70eb6cf1f90bd41232a1976a9b8bf469b7996a064b23dc416ec9bf557e3` |
| Cases | 120 (40 English EN001-EN040, 40 Hindi HI001-HI040, 40 Hinglish HG001-HG040) |
| Recovery snapshot | `snapshots/phase2_independent_acceptance_prechange_20261222/` (173 files, manifest verified) |
| Baseline tests | 678 |
| Final offline tests | **686 passed** (678 + 8 dataset-integrity tests), 0 failed, 0 skipped |
| Validation | `pip check` clean; `ruff check src tests` clean; `ruff format --check` clean |
| Live evaluation | NOT_RUN (to be run manually with the commands in the plan) |

## Milestone status

| Milestone | Status | Notes |
|---|---|---|
| M0 baseline and recovery | PASS | Identity verified; snapshot verified; baseline 678 |
| M1 fresh 120-case dataset | PASS | 120 unique cases, 40/40/40, required categories |
| M2 fixture and evaluator audit | PARTIAL | Fixture expectation check included for note reads; evaluator metrics documented |
| M3 dataset validation and freeze | PASS | Integrity tests pass; hash recorded; dataset frozen |
| M4 offline validation | PASS | 686 tests pass |
| M5 live evaluation preparation | PASS | Commands documented in `PHASE_2_FINAL_INDEPENDENT_ACCEPTANCE_PLAN.md`; inference NOT_RUN |

## Known implementation diagnostics (not dataset defects)

- HI009: the notes cue matches inside "नोटपैड" (implementation limitation).
- HG001 "Calculator app start karo." and HG012 "Notepad pehle kholo phir Calculator.":
  the deterministic parser does not understand these legitimate word orders.
- These cases are kept (they measure real behaviour); the dataset is not edited to fit the parser.

## Resume instructions

1. Read `AGENTS.md` and this file.
2. Run `.\.venv\Scripts\python.exe -m pytest -q` (expect 686 passing).
3. Verify the dataset hash with
   `(Get-FileHash docs\phase2_final_independent_acceptance_v1.json -Algorithm SHA256).Hash`.
4. Run the live commands from the plan in PowerShell with OpenCode inference paused.
