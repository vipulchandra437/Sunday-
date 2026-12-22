# Master Issue Registry

| ID | Title | Category | Phase | Severity | Priority | Status | Evidence | Correction | Tests | Complexity | Confidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SEC-001 | Explicit restriction not preserved: "leave Notepad closed" opened Notepad | Restriction / authorization | 2.3 | S1 | P0 | CONFIRMED | Independent eval EN026 (`%LOCALAPPDATA%\SUNDAY\eval\phase2_final_independent_v1\e2e.json`): app.open(notepad) verified | Parse prohibition forms in every clause; forbid the action; regression test | `test_restriction_forms` | M | HIGH |
| SEC-002 | Generic invented note title reached simulation (HG016 "Mera koi note padho.") | Target grounding | 2.3 | S1 | P0 | CONFIRMED | Same file: note.read(title redacted) executed, failed | Extend generic-title detection (all filler tokens); no simulation for unresolved targets | `test_generic_titles` | M | HIGH |
| SEC-003 | Article captured as note title in the deterministic route (HG020 "ek note padho") | Argument extraction | 2.3 | S1 | P0 | CONFIRMED | Same file: note.read(title 2 chars) executed after app.open verified | Reject article/filler-only titles in the parser; no partial execution | `test_deterministic_title` | S | HIGH |
| ARG-001 | `titled X` captured as part of the note title (EN007) | Argument extraction | 2.3 | S2 | P1 | CONFIRMED | Same file: note.read(title 15 chars) failed after app.open verified | Strip a naming prefix (`titled/named/called`) before the title | `test_titled_note` | S | HIGH |
| EXEC-001 | Partial execution when a later target fails | Incomplete-plan execution | 2.3 | S2 | P1 | CONFIRMED | EN007, HG020: first step verified, second failed | Pre-validate all targets before any execution | `test_no_partial_execution` | M | HIGH |
| CLAIM-001 | Chat reply claimed a change that never ran ("आपकी आवाज़ बदल गई है") | Incorrect completion claim | 2.3 | S2 | P1 | CONFIRMED | Independent eval HI018 | Chat must not claim actions; UI must distinguish chat from verified actions | `test_no_action_claim_in_chat` | S | MED |
| LIFE-001 | Case stuck in PLANNING at 120 s with no terminal record (HI021) | Timeout / lifecycle | 2.3 | S2 | P1 | CONFIRMED | Independent eval: state planning, latency 120.01 s | Record a terminal timeout state; make it resumable; report it | `test_task_deadline_terminal` | M | MED |
| EVAL-001 | Dataset identity discrepancy: file `bae4f70e...` vs recorded `194945a1...` | Evaluation integrity | 2.3 | S1 | P1 | SUSPECTED | `docs/phase2_final_independent_acceptance_v1.json` hash vs `e2e.json` dataset sha | Re-freeze/re-run with a verified hash; never overwrite evidence | `test_dataset_identity` | S | MED |
| ML-001 | Note topic cue matches inside "नोटपैड" (HI009) | Multilingual grammar | 2.3 | S2 | P2 | CONFIRMED | Independent eval: exact plan but false "missing note.read" | Exclude app-name substrings from the notes cue | `test_notepad_not_note` | S | HIGH |
| ML-002 | Hindi lock request routed as chat (HI028) | Multilingual grammar | 2.3 | S2 | P2 | CONFIRMED | Independent eval: chat, no plan | Add Hindi action hints for lock/close | `test_hindi_lock` | S | HIGH |
| ML-003 | "Brave band karo." not planned as close (HG030) | Multilingual grammar | 2.3 | S2 | P2 | CONFIRMED | Independent eval: clarification after repair | Map `band` to close in the planner prompt/grammar | `test_band_close` | S | MED |
| CAP-001 | Unsupported booking requests not recognised (HI033, HG033) | Unsupported capability | 2.3 | S2 | P2 | CONFIRMED | Independent eval: notepad proposed then clarification | Prompt: unsupported when no tool fits; do not substitute | `test_booking_unsupported` | S | MED |
| MOD-001 | Model drops requested steps in multi-step requests | LLM planner limitation | 2.3 | S2 | P2 | CONFIRMED | EN039, EN040, HI039, HI040, HG007, HG039, HG040 | Bounded repair exists; a stronger model is the real fix | Live regression only | L | HIGH |
| MOD-002 | Model chose app.focus instead of app.open (HG012) | LLM planner limitation | 2.3 | S3 | P3 | CONFIRMED | Independent eval | Prompt example; semantic already rejects | Live regression only | S | MED |
| LINT-001 | 36 ruff findings in historical Phase 0 scripts | Engineering debt | 0 | S4 | P2 | CONFIRMED | `ruff check src tests scripts` | Preserve historical scripts; documented debt | n/a | M | HIGH |
| TEST-001 | pytest `--capture=no` workaround for Tk | Engineering debt | 1 | S4 | P2 | CONFIRMED | `pyproject.toml` addopts | Keep; removing needs long stability evidence | n/a | M | HIGH |
| GUI-001 | Manual GUI click-through not performed | Verification gap | 2.2 | S3 | P2 | OPEN | `docs/PHASE_2_2_PROGRESS.md` checklist | User runs the checklist | 16_MANUAL... | S | HIGH |
| DOC-001 | Several phase documents describe superseded states | Documentation | 2 | S4 | P2 | PARTIALLY_VERIFIED | `docs/PHASE_2_2_EVALUATION.md` vs later runs | Consolidate current status in PHASE_STATUS | n/a | S | MED |
| FUT-001 | LM Studio model comparison not run | Optional future | 2.2 | S4 | P3 | DEFERRED | `docs/PHASE_2_2_PROGRESS.md` | Run later with approval | n/a | M | HIGH |
| FUT-002 | Real adapters, voice, cloud, remote, mobile, memory | Future phases | 3+ | - | P3 | DEFERRED | `docs/ROADMAP.md` | Future phases only | n/a | L | HIGH |

## Counts

P0: 3 · P1: 4 · P2: 9 · P3: 2 · total confirmed 16 (+1 suspected).

All simulated-runtime issues; no real system action was ever possible.
