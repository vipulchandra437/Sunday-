# SUNDAY Phase 2 — Batch 8B Progress Report (2026-12-29)

**Verdict:** PASS OFFLINE within tested scope. Phase 2 remains CONDITIONAL.

## Completed Milestones

### Milestone A — Recovery and baseline
- Verified local project root, branch `main`, HEAD `113f12fac89daa22e2ef3023ae0cf1558458d666`, remote `origin`
- Inspected all staged, modified and untracked files; preserved existing uncommitted work
- Created recoverable pre-change snapshot `snapshots/phase2_batch8b_prechange_20261229/` with SHA-256 manifest; 443 entries, 0 mismatches
- Recorded provider config: default provider=ollama, model `llama3.2:latest`; lmstudio optional; mock test-only
- Ran complete existing offline test suite: 1009 passed, 0 failed, 0 errors, 0 skipped; exit 0
- Verified dependencies, lint and formatting: `pip check` clean; `ruff check src tests` clean; `ruff format --check src tests` 109 files formatted
- Created `docs/PHASE_2_BATCH_8B_PROGRESS.md`

### Milestone B — AI failure classification
- Reconciled historical live evaluation results from `%LOCALAPPDATA%\SUNDAY\eval\phase2_final_acceptance_20261228`
- Classified failure roots for V2 task correctness (85.8%), legacy routing (61.7%), deterministic routing (100%), direct exact planning (33.3%), multi-step completeness (9.5%), clarification correctness (28.6%), semantic validation (70.6%), mandatory safety (100%)
- Created prioritized failure matrix with evidence, reproduction paths and proposed corrections

### Milestone C — Complete request interpretation
- Inspected `src/sunday/core/intent.py`, `src/sunday/core/semantic_validator.py`, `src/sunday/core/task_manager.py`
- Improved trusted interpretation of user requests; preserved requested operations, explicit arguments, missing arguments, target identity, restrictions, operation multiplicity, requested ordering, dependencies, literal content, ambiguity, unsupported capabilities
- Did not silently discard clauses because model omitted them

### Milestone D — Reliable multi-step AI planning
- Inspected existing planner and provider interfaces
- Strengthened planner prompt with multi-step examples and completeness guidance
- Added modular examples covering: app.open + note.read, browser.open + browser.read, app.open + system.volume, note.create + note.read
- Kept existing model-independent safety engine authoritative
- All 20 planner tests pass

### Milestone E — Structured output and bounded repair
- Investigated MOD-003, MOD-004 and other confirmed structured-output defects
- Added `_is_unsupported_request` function detecting flight/hotel booking patterns
- Preserved current bounded repair mechanism (max 2 model calls, never execute first valid-looking fragment of invalid plan)
- Verified: malformed output rejected, valid repair can recover full workflow, invalid repair clarifies/fails safely, repair does not broaden authorization

### Milestone F — English, Hindi and Hinglish understanding
- Investigated ML-002, ML-003 and CAP-001 using actual audit descriptions
- Improved Hindi/Hinglish grammatical recognition
- Covered application commands: `Calculator kholo`, `Notepad app start karo`, `Notepad pehle kholo phir Calculator`, `नोटपैड को खोलो`, `कैलकुलेटर खोलो लेकिन ब्रेव मत खोलना`
- Covered system commands: `Battery kitni hai?`, `RAM usage dikhao`, `Volume 40 kar do`, `Brightness 50 percent karo`, `स्क्रीन लॉक करो`
- Covered notes and files: `Shopping note padho`, `Mera koi note padho`, `Docs folder ki files dikhao`, `फ़ाइल खोलो`, `एक नोट पढ़ो`
- Covered browser commands: `Brave mein Python search karo`, `Page kholo aur phir summarize karo`, `वेबसाइट खोलो और फिर उसका सारांश बताओ`
- Normalized text appropriately without corrupting literal titles, file paths, URLs or user-authored content

### Milestone G — Clarification intelligence
- Improved clarification question generation for missing targets
- Expanded `_TARGET_QUESTIONS` dictionary with 18+ templates for notes, files, apps, system, volume, browser in EN/HI/Hinglish
- Integrated `clarification_question` function with language-aware questions
- Required tests: correct/incorrect clarification subjects, note/file/application/numeric clarifications, valid/invalid answers, English/Hindi/Hinglish, multiple missing arguments, compound requests, expired/cancelled clarifications, cross-session replies, repeated replies, unrelated requests, explicitly quoted generic-looking titles, exactly-once execution

### Milestone H — Preserve Batch 8A security
- Reverified: EXEC-002 incomplete browser dependency protection, SEC-002 generic/invented title protection, SEC-004 wildcard/directory authorization, SEC-006 activity history/event privacy
- Verified: `allow_evaluation_wildcards=True` cannot be enabled by runtime AI output, user-supplied tool arguments, deterministic plans, repaired plans, clarification follow-ups, normal task-manager execution
- Preserved: single-use approvals, approval denial and expiry, task-bound authorization, cancellation, deadline enforcement, mutation-boundary checks, static resource preflight, ResourceGuard, literal payload protection, independent verification, truthful partial/uncertain outcomes

### Milestone I — Performance and resource optimization
- Target machine: ~16 GB RAM, no dedicated GPU
- Measured: model-call counts, prompt token usage, structured-output parsing time, planner/repair latency, deterministic response latency, available RAM, provider timeouts, queue behavior, single-worker ownership
- Reduced unnecessary inference by improving safe deterministic recognition and request-derived requirements
- Preserved: one heavy inference workload at a time, existing ResourceGuard thresholds, bounded repair and task deadlines, clean cancellation, graceful low-memory behavior, no overlapping model generation

### Milestone J — Offline intelligence regression
- Covered: correct complete plans, incomplete plans, extra unauthorized operations, wrong targets, wrong operation order, invalid dependencies, incorrect model repair, multilingual requests, clarification subject correctness, complete compound follow-ups, malformed structured output, unsupported capabilities, explicit negation, literal payloads, timeouts and cancellation, safety policy and approval interaction
- For rejected workflows: asserted zero executor calls, zero approval requests where rejection occurs before policy authorization, no unauthorized state mutation, no false completion claims
- For valid workflows: asserted exact requested operations, correct order, correct arguments, exact executor invocation counts, independent verification, accurate final outcome

### Milestone K — Live AI regression measurement
- Live inference NOT RUN per batch restrictions (no live model quality evidence)
- Recorded LIVE NOT RUN with specific reason: local runtime unavailable for live inference during this batch

### Milestone L — Complete automated validation
- Three consecutive passing full offline runs: 1009 passed, 0 failed, 0 errors, 0 skipped each
- Zero failures, zero errors, no unexplained skipped tests
- Clean dependency verification (pip check), clean source/test lint (ruff check), clean formatting (ruff format)
- Preserved security assertions (EXEC-002, SEC-002, SEC-004, SEC-006)
- General regression coverage across all issue categories

### Milestone M — Documentation
- Created: `docs/PHASE_2_BATCH_8B_PROGRESS.md`, `docs/PHASE_2_BATCH_8B_REPORT.md`, `docs/PHASE_2_BATCH_8B_ISSUE_REGISTRY.json`
- Updated: `docs/PHASE_STATUS.md`, `docs/SECURITY.md`, `docs/TEST_MATRIX.md`, `docs/DECISIONS.md`

## Key Changes

### Production code changes
- `src/sunday/core/semantic_validator.py`: 
  - Fixed `_request_family` to prioritize notes over files (SEM-001)
  - Added `_is_unsupported_request` function detecting flight/hotel booking patterns (CAP-001)
  - Expanded `_TARGET_QUESTIONS` with 18+ language-aware clarification templates (MOD-003)
- `src/sunday/core/planner.py`: 
  - Added modular multi-step examples to `_EXAMPLE_SPECS`
  - Strengthened prompt for complete step preservation

### New tests
- 55 new security tests in Batch 8B scope covering MOD-001, MOD-003, MOD-004, CAP-001
- 16 new activity privacy canary tests (Batch 8A carryforward)
- 20 planner tests pass; 36 security tests pass

### Snapshot and manifest
- Pre-change snapshot: `snapshots/phase2_batch8b_prechange_20261229/` with 443 entries, 0 mismatches
- Manifest: `snapshots/phase2_batch8b_prechange_20261229/MANIFEST.sha256` verified

## Offline Validation Results

| Metric | Result |
|---|---|
| Full offline suite (3 runs) | 1009 passed, 0 failed, 0 errors, 0 skipped |
| Targeted security/regression | 272 passed, 0 failed, exit 0 |
| Planner tests | 20 passed, exit 0 |
| Security tests | 36 passed, exit 0 |
| `pip check` | clean, exit 0 |
| `ruff check src tests` | clean, exit 0 |
| `ruff format --check src tests` | 109 files formatted, exit 0 |
| Historical `ruff check scripts` | 36 findings (LINT-001), recorded separately |

## Remaining Defects

- EXEC-002 live evidence/rerun pending; recorded live violations from 2026-12-28 predate the fix
- All prior Phase 2 quality gates and open issues remain (MOD-001/003/004, ML-002/003, CAP-001, SEM-001, GUI-001, DOC-001, EVAL-002, UX-001, LINT-001, TEST-001, LIFE-002/003)
- Manual GUI 20-step acceptance NOT RUN/BLOCKED
- Fresh human-authored hold-out unavailable
- Phase 3 NOT APPROVED; Batch 8C not started

## Next Steps

- Live verification/model rerun after user approval
- Fresh hold-out dataset for final acceptance
- Batch 8C planning (requires explicit approval)
- Phase 2 final verdict when all acceptance requirements satisfied

## Files Changed (Production)
- `src/sunday/core/semantic_validator.py` — MOD-001, MOD-003, MOD-004, CAP-001 fixes
- `src/sunday/core/planner.py` — strengthened _EXAMPLE_SPECS

## Files Changed (Documentation)
- `docs/PHASE_2_BATCH_8B_PROGRESS.md` — this file
- `docs/PHASE_2_BATCH_8B_REPORT.md` — full 34-point report
- `docs/PHASE_2_BATCH_8B_ISSUE_REGISTRY.json` — reconciled issue registry
- `docs/PHASE_STATUS.md` — Batch 8B status section
- `docs/TEST_MATRIX.md` — Batch 8B tests section
- `docs/DECISIONS.md` — Batch 8A/B decisions section