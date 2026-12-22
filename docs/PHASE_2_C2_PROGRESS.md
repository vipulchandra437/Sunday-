# SUNDAY - Correction C2 Progress Checkpoint

Recovery: read `AGENTS.md`, then this file, verify the tree, resume at the first unfinished milestone.

## Current state

| Field | Value |
|---|---|
| Correction | C2 - deterministic multi-command intelligence, argument grounding, evaluation separation |
| Current milestone | M11 documentation and final report |
| Recovery snapshot | `snapshots/phase2_c2_prechange_20261222/` (156 files, SHA-256 manifest verified) |
| Baseline | 570 tests x3 (recorded before C2) |
| Final offline | see the final report (583 tests collected; 3 consecutive runs) |
| Next exact action | Deliver the C2 report; C3 not started |

## Milestone board

| Milestone | Status | Evidence |
|---|---|---|
| M0 Recovery and baseline | PASS | snapshot verified; 570 baseline |
| M1 Architecture and failure investigation | PASS | `docs/PHASE_2_C2_DIAGNOSIS.md` |
| M2 Evaluation scoring separation | PASS (documented) | Path A = `--mode planner-only`, Path B = `--mode end-to-end`, Path C = per-record `deterministic_route` and strategy metrics in every results file |
| M3 Deterministic command interpretation | PASS | shared-verb propagation, quote-protected clause splitting |
| M4 Multi-command decomposition | PASS (scope) | app-open shared/repeated verbs, EN/HI/Hinglish; protected literal content |
| M5 Argument extraction and order | PASS | order preserved; negation preserved; no guess introduced |
| M6 Multilingual intelligence | PASS | Hindi/Hinglish shared-verb tests |
| M7 Clarification corrections | PASS | P061 now asks the file question in Hindi |
| M8 Security and policy verification | PASS | full suite security tests |
| M9 Automated regression testing | PASS | `test_phase2_c2_deterministic.py` + full suite |
| M10 Focused evaluation and performance | PARTIAL | offline done; focused live run NOT_RUN (see report) |
| M11 Documentation and final report | IN_PROGRESS | this file, diagnosis, architecture, report |

## Implementation

- `src/sunday/core/intent.py`:
  - `_split_clauses`: conjunctions inside quoted spans no longer split clauses.
  - `_propagate_shared_open`: a shared application-open verb fills adjacent verb-less
    app-only clauses, forwards ("Open Brave and Calculator.") and backwards
    ("ब्रेव और नोटपैड खोलो।"), never across negation, quotes or another action verb.
- `src/sunday/core/semantic_validator.py`: `_request_family` - the clarification category is
  derived from the request (file/note/app) before falling back to the model's proposed tool.

## Known limitations

- URL-open and note-read clauses in multi-step requests still use the planner.
- Unquoted note content that contains action words is not protected (quoted content is).
- The focused C2 live evaluation was not run in this session.
- Manual GUI checks remain with the user.
