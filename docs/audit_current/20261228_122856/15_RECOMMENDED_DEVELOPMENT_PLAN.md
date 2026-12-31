# Recommended Development Plan

No fixes are implemented by this audit. The plan preserves Phase 2 gates unchanged and stops at the
Phase 3 boundary. Ordering is by closure risk and smallest complete change.

## Immediate verification (no code change, still BLOCKED)

**User runs the 20-step manual GUI checklist** (`16_MANUAL_GUI_ACCEPTANCE_CHECKLIST.md`) on the current
build and records PASS/FAIL with observed details. All 20 steps are currently NOT CHECKED / BLOCKED.
This does not fix quality gates and is not a substitute for fresh evaluation evidence.

## Next smallest development task (recommended first code work)

### Batch 8A - P0 semantic completeness for dependent browser actions (small, focused)

Problem: six recorded cases (`EN039`, `EN040`, `HI039`, `HI040`, `HG039`, `HG040`) completed while only
the first browser step executed. This violates the unchanged zero-incomplete-plan-execution gate.

Scope:
1. In `src/sunday/core/semantic_validator.py`, when the request asks to open/search a browser target and
   then read/summarize "the tab", require the corresponding `browser.read`/`browser.summarize` step; an
   open/search-only plan must be rejected as incomplete (or repaired within the existing bounded repair).
2. Do not change model, prompts, provider configuration, or real automation.
3. Add offline regression tests for the six recorded dependency cases plus a security test asserting an
   incomplete plan is never executed or transitioned to `completed`.

Definition of done:
- Targeted tests pass; full 903+ suite remains green; `ruff check/format src tests` clean.
- A scripted/local probe of an open-only plan returns `ok=False` and execution is refused.
- Record the result in the active progress checkpoint; live re-evaluation is a separate approved run.

## Follow-up batches (ordered, after 8A is accepted)

| Batch | Scope | Issues | Effort | Verification |
|---|---|---|---|---|
| 8B | Remove literal `"*"` wildcard grounding shortcut; tighten directory/target grounding; strengthen generic-title rejection; add semantic security tests independent of preflight | SEC-004, SEC-002 | S-M | Security probes `ok=False`; no invented/wildcard/directory target reaches simulation; HG016-style tests |
| 8C | Deterministic/multilingual grammar: Hindi lock action cues; Hinglish `band` -> close; unsupported booking/chat response | ML-002, ML-003, CAP-001 | S | Unit/intent tests for HI028/HG030/HI033/HG033; live cases return correct confirm/unsupported path |
| 8D | Clarification subject and quality: fix `_request_family` files-before-notes; improve specific missing-target questions; remove generic fallback where target is known; planner clarification repair | SEM-001, MOD-003, MOD-004 | M | Clarification benchmark >=90%; EN023 returns note question; failed IDs covered |
| 8E | Model limitation decision (requires user approval): benchmark a stronger local model and a fresh human-authored hold-out; keep temperature/seed/resource rules; never run two heavy models | MOD-001, EVAL-002 | L/M | Fresh hold-out recorded without tuning; gates unchanged; explicit decision whether to accept documented limitation or keep Phase 2 CONDITIONAL |
| 8F | Privacy/lifecycle/docs debt: redact path/URL in activity capability; prune approval maps; use injected clock; atomic finish + transition table; mode-aware prompt/UI copy; README/PHASE_STATUS consolidation | SEC-006, LIFE-002, LIFE-003, UX-001, DOC-001 | S-M | Privacy tests, long-session/fake-clock tests, concurrency single-final test, doc consistency check |
| 8G | Preserve historical Phase 0 lint debt; keep `--capture=no` until stable evidence exists | LINT-001, TEST-001 | S | Documented baseline; no silent rewrite of historical evidence |

## Explicitly not recommended now

- No real Windows/Brave/file/power automation, no Phase 3 work, no cloud AI, no remote access, no voice,
  no memory persistence, no background/autostart.
- No dependency installation, model download, provider/config change, or live model evaluation without
  explicit prior user approval.
- No lowering Phase 2 gates or excluding failed records to make metrics pass.
- No wide refactor or rewrite of the regex-heavy intent/semantic modules while targeted fixes suffice.

## Closure decision path

After Batch 8A/8B and whichever quality batches are approved, the user must still complete manual GUI
evidence and a fresh hold-out evaluation. Until both the unchanged quality/safety gates and manual GUI
pass, Phase 2 remains **CONDITIONAL** and Phase 3 remains **NOT STARTED / NOT APPROVED**.
