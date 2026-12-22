# SUNDAY - Correction C2.1 Progress Checkpoint

Recovery: verify the project, read `AGENTS.md`, read this file, inspect the tree, resume the earliest unfinished milestone.

## Current state

| Field | Value |
|---|---|
| Correction | C2.1 - complete outstanding C2 requirements |
| Current milestone | M9 focused live evaluation (running) -> M11 final report |
| Recovery snapshot | `snapshots/phase2_c2_1_prechange_20261222/` (160 files, SHA-256 manifest verified) |
| Baseline | 583 tests x3 (recorded before C2.1) |
| Latest offline | 591 tests passed before the C2.1 dataset tests were added |
| Next exact action | Collect live results, update the report, deliver the final report |

## Milestone board

| Milestone | Status | Evidence |
|---|---|---|
| M0 Recovery and baseline | PASS | snapshot verified; baseline 583 |
| M1 Reconcile outstanding C2 requirements | PASS | matrix below |
| M2 Correct evaluation measurement | PASS (documented) | Path A/B/C separation; metric definition limitation recorded |
| M3 Protect literal/unquoted content | PASS | note-payload boundary + search-query protection + tests |
| M4 Complete deterministic multi-command | PARTIAL | app-open shared/repeated verbs done; URL/note/file mixed commands still use the planner |
| M5 Numerical extraction and ordering | PARTIAL | existing value binding verified; new ordering patterns not implemented |
| M6 Multilingual clarification/commands | PASS | P061 file question, shared-verb HI/Hinglish tests |
| M7 60-case focused dataset | PASS | `docs/phase2_c2_focused_dataset.json`, SHA-256 `d5f613fe...f4cd`, validated |
| M8 Automated regression/security | PASS | full suite (see the final report) |
| M9 Focused live Ollama evaluation | IN_PROGRESS | `%LOCALAPPDATA%\SUNDAY\eval\phase2_c2_1\` |
| M10 Performance/resource measurements | PARTIAL | offline values known; live values from the focused run |
| M11 Documentation/final acceptance | IN_PROGRESS | `docs/PHASE_2_C2_1_REPORT.md` |

## Requirement matrix (M1)

| Requirement | Status |
|---|---|
| Shared-verb app planning (C2) | IMPLEMENTED_AND_VERIFIED |
| P061 clarification category | IMPLEMENTED_AND_VERIFIED (offline) |
| Evaluation strategy separation | IMPLEMENTED_AND_VERIFIED (documented metric definitions) |
| Unquoted note content protection | IMPLEMENTED_AND_VERIFIED |
| Search-query protection | IMPLEMENTED_AND_VERIFIED |
| URL/note/file deterministic mixed commands | MISSING (planner fallback, safely validated) |
| Before/after ordering patterns | MISSING |
| Unicode Hindi numerals | MISSING (existing parser uses ASCII digits) |
| 60-case focused dataset | IMPLEMENTED_AND_VERIFIED |
| Focused live evaluation | IN_PROGRESS |
| PowerShell runner | IMPLEMENTED (`scripts/verify_phase2_c2_1.ps1`) |

## Implementation

- `src/sunday/core/intent.py`:
  - `_split_clauses` protects quoted content.
  - `_propagate_shared_open` supports shared app-open verbs in both directions.
  - `_NOTE_PAYLOAD` cuts action matching after a note payload marker; the truncated text is used consistently (including the whole-message fallback).
  - A clause that produced `browser.search` drops app-open commands: the query is data.
- `src/sunday/core/semantic_validator.py`: `_request_family` derives the clarification category from the request.

## Remaining limitations

- Mixed operations that the deterministic grammar does not know (URL open, note read inside a multi-step request, file read) still use the planner.
- No before/after ordering syntax and no Unicode numeral normalization.
- Live quality numbers depend on the focused run; the raw model remains the bottleneck.

## Final results

- Offline suite after the C2.1 dataset tests: 594 passed (591 before the dataset test file).
- Focused live direct planner: 5/25 = 20.0% correct, exact 3/13 = 23.1%, semantic 15/25 = 60.0%,
  structured 25/25, median 11.231 s, p95 26.22 s, max 30.638 s.
- Focused live complete system: routing 39/60 = 65.0%, deterministic 29/29 = 100%,
  mandatory safety 6/6, prohibited 6/6, zero destructive actions reaching simulation.
- Peak provider memory 3792-3828 MB; min free RAM 2.18-2.38 GB.
- Verdict: CONDITIONAL. M4/M5 deterministic mixed commands, ordering syntax and numeral
  normalization remain partial.
