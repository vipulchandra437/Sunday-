# SUNDAY Project Status Audit - 2026-12-23

Read-only audit. Evidence labels: **VERIFIED** (checked now), **REPORTED** (documented earlier,
not re-checked), **NOT CHECKED**.

## 1. Project identity and Git state (VERIFIED)

| Field | Value |
|---|---|
| Folder | `D:\Project Work\sunday` |
| Git root | `D:\Project Work\sunday` |
| Branch | `main` |
| HEAD | `ba433d6` "Close Batch 2: deadline-expiry tests green and final report" |
| Working tree | clean (no modified or untracked files) |
| Remote | `https://github.com/vipulchandra437/Sunday-.git`, in sync with HEAD |
| Manifest | `pyproject.toml` name = `sunday`; `src/sunday/` exists |

No concurrent file modification was observed during this audit.

## 2. Overall health verdict: CONDITIONAL

The software is healthy and safe in its simulated scope (all checks green), but Phase 2
acceptance is not complete: the planner's accuracy on unseen wording is below target, and
manual GUI verification and a live post-correction regression are outstanding.

## 3. Current development phase

Phase 2 - Agent intelligence and safety engine. Implemented and heavily tested; acceptance
CONDITIONAL. Corrections C1, C2 and Batches 1-2 are done offline. Phase 3 has not started.

## 4. Phase-by-phase completion

| Phase | Status | Evidence |
|---|---|---|
| 0 | COMPLETE | commit `4d7f8dc` |
| 0.1 | COMPLETE | docs/DECISIONS, benchmarks |
| 1 | PASS (conditional items) | live smoke `docs/phase1_live_smoke.json` |
| 2 / 2.1 / 2.2 / 2.3 | CONDITIONAL | phase reports, live evaluations |
| C1 / C2 / C2.1 | PASS offline (C1 live safety verified) | `docs/PHASE_2_C1_REPORT.md`, `docs/PHASE_2_C2_*` |
| Batch 1 (SEC-001..003, EXEC-001) | PASS offline | `docs/PHASE_2_BATCH_1_REPORT.md` |
| Batch 2 (ARG-001, CLAIM-001, LIFE-001) | PASS offline | `docs/PHASE_2_BATCH_2_REPORT.md` |
| 2.4 | NOT STARTED | no phase 2.4 work exists |
| 3-11 | NOT STARTED | `docs/ROADMAP.md` |

## 5. What the project can do today

Local CustomTkinter chat with Ollama (`llama3.2:latest`), loopback-only; multilingual
deterministic commands; structured planning with one bounded repair; bidirectional semantic
validation with target grounding; restrictions; policy with single-use approvals; simulated
execution of 25 tools with independent verification; clarification with bounded follow-ups;
ResourceGuard memory protection; provider-aware evaluation tooling.

## 6. What is simulated or not implemented

Every tool is simulated (apps, files, notes, browser, system settings, power). No real
Windows/browser/file/power control, no voice, cloud AI, remote access, mobile app or persistent
memory.

## 7. Confirmed problems

Current open issues (from `docs/audit/20261222_1520/13_MASTER_ISSUE_REGISTRY.md`, reconciled):

| ID | Problem | Status |
|---|---|---|
| EVAL-001 | Recorded dataset identity `194945a1...` differs from the frozen file `bae4f70e...`; the evaluator hashes raw bytes, so the run likely used an older file copy | OPEN (suspected, unresolved) |
| UW-001/002/003 | Planner accuracy and multi-step completeness below target on fresh data | OPEN (model limitation) |
| GUI-001 | Manual GUI click-through not performed | OPEN (needs user) |
| LINT-001 | 36 ruff findings in historical Phase 0 scripts | ACCEPTED DEBT |
| TEST-001 | `--capture=no` Tk workaround | ACCEPTED DEBT |
| DOC-001 | Some older phase reports describe superseded states | PARTIAL |

Previously reported possible issues, checked against current code and tests:

| Report | Finding | Label |
|---|---|---|
| Expired tasks still executing delayed work | Terminal-state guards after planning plus the deadline watchdog | VERIFIED FIXED (tests `test_batch2_deadline_expiry.py`) |
| File clarifications interpreted as app names | Clarification category now comes from the request (`_request_family`) | VERIFIED FIXED (offline test) |
| Unrelated replies used as note titles | Follow-ups accept only known note titles or path-like file answers | VERIFIED FIXED (tests) |
| Incorrect clarification scoring | The legacy end-to-end metric still requires a deterministic route for clarification cases; a separate V2 task-correctness metric was added and the legacy metric was intentionally preserved | PARTIALLY ADDRESSED (metric-definition limitation reported) |
| Note titles in evaluation snapshots | The evaluator stores a simulated-state snapshot that includes note inventory titles (metadata, not note bodies); raw arguments are redacted | REPORTED, open question - no data-loss or privacy breach found |

Line numbers: the registry cites the relevant functions rather than fixed lines; the source is
`src/sunday/core/{intent,semantic_validator,task_manager}.py` and `scripts/phase2_2_evaluation.py`.

## 8. Test and validation results (VERIFIED, 2026-12-23)

| Check | Command | Result |
|---|---|---|
| Dependency consistency | `python -m pip check` | No broken requirements |
| Lint | `python -m ruff check src tests` | All checks passed |
| Formatting | `python -m ruff format --check src tests` | 96 files already formatted |
| Full offline suite | `python -m pytest -q` | **762 passed**, 0 failed, 0 errors, 0 skipped, 30.5 s, exit 0 |

Not run: live Ollama evaluation, browser/cross-runtime E2E, manual GUI checks. Windows-specific
behaviour was checked on this Windows machine only through the test suite; no real system
actions were executed.

## 9. Remaining work (priority)

1. Resolve EVAL-001 (explain the dataset identity discrepancy).
2. Complete the manual GUI checklist (`docs/audit/20261222_1520/16_MANUAL_GUI_ACCEPTANCE_CHECKLIST.md`).
3. Run a live regression after the Batch 1/2 corrections (`121`, `56`, `90`, `120` sets).
3. Improve planner multi-step completeness (model limitation; consider a stronger local model later with approval).
4. Finish the Audit V2 deliverables (`docs/audit_v2/20261222_2158/00_AUDIT_PROGRESS.md`).
5. Optionally clear the accepted lint/test debt.

## 10. Needed to close Phase 2

A live regression with the final code, the manual GUI checklist, and an honest verdict on the quality gates (PASS if met, otherwise CONDITIONAL with the model limitation documented).

## 11. Is Phase 3 ready?

**No.** Real adapters would multiply the consequences of the planner's remaining errors, and the manual GUI verification has not happened. Phase 3 needs explicit user approval, a planner-model decision and per-adapter security review.

## 12. Recommended next step

Do the manual GUI checklist, then run the live regression commands from
`docs/PHASE_2_FINAL_INDEPENDENT_ACCEPTANCE_PLAN.md` with OpenCode inference paused.
