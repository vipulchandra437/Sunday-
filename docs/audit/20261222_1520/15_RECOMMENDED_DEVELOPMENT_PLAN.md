# Recommended Development Plan (correction batches)

Assumptions for effort: one experienced engineer, the existing codebase and test suite, no new
dependencies, no live model runs counted inside the estimate (each live run adds ~30-90 min
wall-clock). Ranges are estimates, not commitments.

## Group A - Mandatory Phase 2 closure

**Batch 1 (P0/P1 safety) - small/medium (~1-3 days)**
Issue IDs: SEC-001, SEC-002, SEC-003, EXEC-001.
Root causes: restriction clauses are not parsed as prohibitions; filler/generic titles pass
grounding; targets are validated per step at execution rather than before it.
Files: `src/sunday/core/intent.py`, `semantic_validator.py`, `task_manager.py`.
Implementation: prohibition extraction per clause (EN/HI/Hinglish), filler-token rejection for
target arguments, pre-execution validation of every step's target/args, no simulation on any
failure.
Tests: restriction forms, generic titles, article titles, partial-execution spy tests.
Security: no action may run after a failed validation; state unchanged.
Acceptance: EN026/HG016/HG020-style records show zero executed steps.

**Batch 2 (P1 correctness) - small (~1 day)**
Issue IDs: ARG-001, CLAIM-001, LIFE-001.
Implementation: strip `titled/named/called` before the title; chat may not claim actions; a task
that exceeds its deadline records a terminal `EXPIRED/TIMEOUT` state and is resumable.
Tests: titled note, fabricated claim, deadline terminal state.

**Batch 3 (evaluation integrity) - small**
Issue ID: EVAL-001. Determine whether `194945a1...` is a canonicalised identity or an older
dataset file; document it; never overwrite evidence; re-run only with a verified hash.

**Batch 4 (P2 multilingual) - small/medium (~1-2 days)**
Issue IDs: ML-001, ML-002, ML-003, CAP-001.
Implementation: word-boundary note cue excluding "नोटपैड", Hindi action hints for lock/close,
`band` mapping, an explicit unsupported response for booking-style requests.
Tests: the named cases plus variants.

**Batch 5 (acceptance) - medium**
Manual GUI checklist + a regression run of the frozen 120-case dataset after batches 1-4.
Acceptance: documented targets met, or an honest CONDITIONAL verdict with the remaining model
limitations.

## Group B - Mandatory before Phase 3 (real adapters)
Real adapter design per tool, permission boundaries, deny-list path checks, browser profile
isolation, and a security review for each adapter. Not before batches 1-5.

## Group C - Recommended usability
GUI distinction between chat claims and verified actions; clearer partial-failure messages.

## Group D - Optional technical
Script lint debt (36), Tk capture workaround, planner prompt size headroom.

## Group E - Future development
Phase 3-11 as in `18_FUTURE_PHASE_ROADMAP.md`.

## Model question
Batches 1-4 are achievable with the existing `llama3.2:latest`. G1 (multi-step omission) is a
model limitation; benchmark a stronger local model later, with approval, before deciding.
