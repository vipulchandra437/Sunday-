# Recommended Development Plan (Proposal Only - Not Implemented by Audit)

No implementation was started by this audit. Every step below requires explicit user
approval; Phase 3 remains unapproved. Keep all tools simulated until Phase 3 approval.

## 0. Required manual verification (currently BLOCKED)

- User executes all 20 steps in `16_MANUAL_GUI_ACCEPTANCE_CHECKLIST.md` on the current build
  and records PASS/FAIL/NOT RUN with observed details. No automated test substitutes.

## 1. Batch 8A closure: live rerun of EXEC-002 (already code-fixed in working tree)

- Working tree already contains Batch 8A semantic dependency validation and 7 passing
  security tests; offline probes reject all six EN/HI/HG039-040 incomplete plans and block
  approval bypass.
- After explicit approval and while only one heavy local model is loaded, rerun the
  dependency cases live (or the accepted regression set) and confirm zero incomplete plans
  reach simulation/completion. Update acceptance evidence with new timestamped files; never
  overwrite historical evidence. No model/prompt/provider change needed for EXEC-002.

## 2. Batch 8B: target grounding and SEC-002/SEC-004

- Remove unconditional `"*"` acceptance in `_grounded_target` (`semantic_validator.py:445`).
- Add `file.list` directory to `_TARGET_ARGS` and ground it to the request; reject wrong
  directories.
- Reject request-echo imperative titles (`koi note padho`, equivalents across EN/HI/Hinglish)
  in generic-title/grounding logic; never rely on preflight alone.
- Add security tests for wildcard, wrong directory, echo titles, and zero simulation on
  unresolved targets. Rerun offline suite and probes.

## 3. Batch 8C: multilingual routing gaps (ML-002, ML-003, CAP-001)

- Add Hindi lock/shutdown/restart action cues and confirm paths; test HI028 offline and live.
- Map Hinglish `band` to close semantics; test HG030.
- Detect unsupported capabilities (booking) and return a clear safe unsupported response;
  tests for HI033/HG033 and unseen phrasing.

## 4. Batch 8D: clarification subject/quality (SEM-001, MOD-003, MOD-004)

- Fix `_request_family` priority so note requests ask about notes (`semantic_validator.py:772-780`).
- Improve missing-target repair and specific clarification questions; remove generic fallback
  where the target family is known.
- Add regressions for failed clarification IDs and structured-output invalid cases; preserve
  bounded two-call repair and terminal timeout behavior.

## 5. Batch 8E: model / hold-out decision (MOD-001, MOD-003, MOD-004, EVAL-002)

- Small `llama3.2` is strongly model-limited on multi-step completeness, clarification, and
  structured output (recorded exact 10/30, multi-step 2/21, clarification 6/21).
- With explicit user approval, benchmark a stronger local model (one heavy model at a time,
  no cloud fallback, no config change without approval) against unchanged gates, and create
  a genuinely fresh human-authored hold-out not used for tuning.
- If the user decides not to pursue model/hold-out work, record an explicit scope decision;
  Phase 2 stays CONDITIONAL until closure criteria are accepted or met.

## 6. Batch 8F: privacy, lifecycle, UI copy and docs debt

- SEC-006: remove/hash `path` and `url` from `ActivityRecord.capability` and add them to
  redaction; fix docstring to match behavior. Privacy tests must assert no paths/URLs in
  activity records.
- UX-001: make config prompt/hints and window title mode-aware; update UI docstring.
- DOC-001: reconcile `PHASE_STATUS.md` and `README.md` top sections with 2026-12-28
  CONDITIONAL state and current counts; resolve/remove references to missing docs.
- LIFE-002/LIFE-003: prune terminal approvals, inject clock for wait timeout, add valid
  transitions and atomic finish guard; extend event-controlled concurrency tests.
- LINT-001/TEST-001: document historical script lint baseline or scope ignore; revisit
  `--capture=no` only after stability evidence.

## Ordering and acceptance

1. Manual GUI checklist (user) — currently blocks acceptance evidence.
2. Live EXEC-002 rerun after approval — smallest live closure item.
3. Batches 8B-8D offline (system-fixable defects and multilingual/UX quality).
4. Batch 8E model/hold-out decision with explicit approval.
5. Batch 8F debt cleanup; rerun full offline suite, ruff, pip check, and live gates.
6. Only after Phase 2 closure criteria are met and user approves may Phase 3 begin.
