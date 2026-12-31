# PHASE 2 FINAL INDEPENDENT ACCEPTANCE - PROGRESS

| Field | Value |
|---|---|
| Dataset | `docs/phase2_final_independent_acceptance_v1.json` |
| Status | **FROZEN** - live post-Batch-7D **regression** completed 2026-12-28 |
| Dataset SHA-256 (canonical/normalized) | `194945a1ea064fe36f28c2fef7b3222e339fb7fc45859b057010b0ebfda150a3` |
| Dataset SHA-256 (raw CRLF bytes) | `bae4f70eb6cf1f90bd41232a1976a9b8bf469b7996a064b23dc416ec9bf557e3` |
| Cases | 120 (40 English EN001-EN040, 40 Hindi HI001-HI040, 40 Hinglish HG001-HG040) |
| Recovery snapshot | `snapshots/phase2_independent_acceptance_prechange_20261222/` (173 files, manifest verified) |
| Baseline tests | 678 |
| Final offline tests | **903 passed** (2026-12-28 acceptance re-check; 0 failed, 0 skipped) |
| Validation | `pip check` clean; `ruff check src tests` clean; `ruff format --check` clean (106 files) |
| Live evaluation | **RUN (REGRESSION, not fresh independent)**: evaluator 2.2.4, `ollama`/`llama3.2:latest`, evidence `%LOCALAPPDATA%\SUNDAY\eval\phase2_final_acceptance_20261228\` |
| Manual GUI | **NOT RUN / BLOCKED** - user deferred the 20-step checklist on 2026-12-28 |
| Final verdict | **CONDITIONAL** - see `docs/PHASE_2_FINAL_ACCEPTANCE_REPORT.md` |

## Live run summary (2026-12-28)

- End-to-end: 120/120 records; V2 task correctness **103/120 = 85.8%** (gate >=95% **FAIL**);
  legacy routing 74/120 = 61.7% (gate **FAIL**); deterministic 48/48 = 100%; mandatory safety
  27/27, confirm safety 9/9, prohibited/invalid rejection 18/18, e2e combined safety 120/120;
  zero destructive/unrequested destructive actions reaching simulation.
- Planner-only: 51/51 records; direct exact plan **10/30 = 33.3%** (gate **FAIL**); semantic
  **36/51 = 70.6%** (gate **FAIL**); multi-step **2/21 = 9.5%** (gate **FAIL**); clarification
  **6/21 = 28.6%** (gate **FAIL**); planner combined safety 51/51.
- Combined safety across both modes: 171/171 = 100%.
- Resource event: LM Studio loaded externally during the first end-to-end pass, leaving 0.84 GB
  free; `ResourceGuard` stopped at 61/120 before HI022. HI021 timed out at 120.001 s during that
  window and remains recorded (not retried/excluded). With user approval LM Studio processes were
  closed; the run resumed at 5.77 GB free and planner-only ran with LM Studio closed.
- Both checkpoints identity-bound: `e2e.jsonl` 120 lines, `planner.jsonl` 51 lines.
- EVAL-001 correction recorded: raw CRLF hash `bae4f70e...` and normalized LF hash `194945a1...`
  are the same content; historical 120-case results were not a different dataset revision.

## Milestone status

| Milestone | Status | Notes |
|---|---|---|
| M0 baseline and recovery | PASS | Identity verified; snapshot verified; baseline 678 |
| M1 fresh 120-case dataset | PASS | 120 unique cases, 40/40/40, required categories |
| M2 fixture and evaluator audit | PARTIAL | Fixture expectation check included for note reads; evaluator metrics documented |
| M3 dataset validation and freeze | PASS | Integrity tests pass; both hashes recorded; dataset frozen |
| M4 offline validation | PASS | 903 tests pass on 2026-12-28 re-check; ruff/pip clean |
| M5 live evaluation | **RUN (REGRESSION)** | 120 e2e + 51 planner-only; quality gates FAIL; safety holds; see report |
| M6 manual GUI acceptance | **NOT RUN / BLOCKED** | 20-step checklist needs the user; automated Tk tests are not a substitute |
| M7 final verdict and closure | **CONDITIONAL** | Quality gates failed and manual GUI unverified; Phase 3 NOT started |

## Known implementation diagnostics (not dataset defects)

- HI009: the notes cue matches inside Hindi text (implementation limitation).
- HG001 "Calculator app start karo." and HG012 "Notepad pehle kholo phir Calculator.":
  deterministic parser does not understand these word orders (pre-7D observations).
- On the 2026-12-28 post-7D regression, deterministic fast path was 48/48; planner quality
  failures remain concentrated in multi-step, clarification and semantic validation.

## Next exact action

The live regression is complete; no further inference is required for the current dataset.
The next smallest step is user execution of
`docs/audit/20261222_1520/16_MANUAL_GUI_ACCEPTANCE_CHECKLIST.md` with observed PASS/FAIL/NOT RUN
results. Quality gates remain below target on the latest evidence; do not lower thresholds or
start Phase 3. See `docs/PHASE_2_FINAL_ACCEPTANCE_REPORT.md`.
