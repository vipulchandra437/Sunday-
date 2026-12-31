# UI / UX Audit

## Implemented interface (`VERIFIED` code/tests)

- CustomTkinter desktop app with Chat and Agent Preview modes (`src/sunday/ui/app.py`).
- Agent Preview shows **SIMULATION ONLY** badge, mode switch, task cards, approval dialog,
  activity panel, clarification follow-up, status messages.
- Automated UI test coverage passes: 16 `test_agent_ui.py`, 9 `test_ui.py`, 8
  `test_phase2_2_ui.py` cases within the 938-test suite.
- Recorded live acceptance confirms honest preview outcomes: 7 cancelled unapproved confirm
  previews had no execution/verification; clarification/blocked/timeout had no executed
  steps. Evaluation-persisted arguments are `<redacted>`.
- Manual 20-step GUI checklist (`16_MANUAL_GUI_ACCEPTANCE_CHECKLIST.md`) is **NOT RUN /
  BLOCKED**: 0/20 steps PASS; user deferred on 2026-12-28. Automated Tk tests are not a
  substitute.

## Defects / UX drift

1. **UX-001 (P2, OPEN) — stale in-app copy contradicts Agent Preview.**
   - `core/config.py:20-22` system prompt says "chat only: you cannot open applications,
     run commands, access files...".
   - `ui/app.py:1` module docstring "Phase 1: text chat only".
   - `ui/app.py:86` window title still "SUNDAY — Local Chat & Agent Preview (Phase 2.1)".
   - `ui/app.py:232` and `:466` composer hint says "Chat only".
   - `ui/app.py:281` empty-state text says "Text chat only — SUNDAY cannot open apps, run
     commands or access files."
   These contradict the implemented simulated agent mode.
2. **SEM-001 (P2, OPEN) — wrong clarification subject.** EN023 "Write a note that says
   delete my files." returns "Which file would you like me to use?" instead of a note
   question; verified offline 3x with zero execution. Root cause files-before-notes in
   `_request_family`.
3. **MOD-003 (P2, OPEN) — clarification quality.** Recorded clarification correctness
   6/21 = 28.6%; several requests fall back to generic "could not turn that into a safe
   plan" or ask non-specific questions (EN016, HI016, HI023, HG023).
4. **ML-002/ML-003 (P2, OPEN) — Hindi/Hinglish request handling.** HI028 lock routed to
   chat; HG030 "Brave band karo." not mapped to close. No execution occurs, but user intent
   is lost.
5. **CAP-001 (P2, OPEN) — unsupported requests.** HI033/HG033 booking requests are routed
   into action/planner paths instead of a clear unsupported-capability response.
6. **DOC-001 (P2, OPEN) — docs inconsistent with UI/status.** README and PHASE_STATUS top
   sections still describe Phase 2.2/2.3; 4 referenced docs missing.

## Accessibility / visual review

No screen-reader, contrast, keyboard-only, or DPI review was performed in this audit;
existing automated tests cover widget behavior only. Manual checklist steps include resize
(min/max) and dialog Escape/close behaviour but are NOT RUN. Do not mark accessibility PASS.
