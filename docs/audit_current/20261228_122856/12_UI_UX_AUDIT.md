# UI / UX Audit

## Implemented UI (`VERIFIED` code and automated tests)

- Minimal CustomTkinter desktop app (`ui/app.py`, 651 lines) with Chat and Agent Preview modes,
  transcript, task cards, activity panel, approval dialog, Stop, Clear Chat and mode-switch lock while
  busy. Window title: `SUNDAY — Local Chat & Agent Preview (Phase 2.1)`.
- Message pump every 50 ms drains UI, chat session and agent queues; stale task IDs filtered; Stop
  cancels session and active agent task; closing cancels and destroys cleanly.
- Approval dialog (`ui/approval_dialog.py`): Deny default focus; Enter and Escape deny; window close
  denies; `grab_set` after 50 ms; single-decision guard; no always-allow option.
- Automated Tk coverage: `test_ui.py` (9), `test_agent_ui.py` (16), `test_phase2_2_ui.py` (8) plus
  approval/clarification/UI tests in the 903-case suite; all pass offline.
- Activity panel consumes bounded in-memory records (max 50).

## Confirmed UX/copy problems

1. **Stale in-product copy (UX-001, P2)**: `core/config.py:19-25` system prompt says SUNDAY "currently
   provides text chat only: you cannot open applications, run commands, access files or control the
   computer." The empty transcript hint (`ui/app.py:280-283`) says "Text chat only — SUNDAY cannot open
   apps, run commands or access files." Both are misleading when Agent Preview is available. Window
   title still says "(Phase 2.1)" (`ui/app.py:86`).
2. **Wrong clarification question (SEM-001, P2)**: recorded `EN023` note request displayed "Which file
   would you like me to use?" (`semantic_validator.py:762-767` chooses file family before note).
3. **Generic clarification fallbacks (MOD-003, P2)**: recorded EN016/HI016/HI023/HG023 showed generic
   "I could not turn that into a safe plan..." instead of a specific missing-target question; poor
   explainability.
4. **Unsupported requests substituted (CAP-001, P2)**: HI033 asked which app to open for a flight
   booking request, which is confusing; HG033 gave generic fallback instead of "not supported".
5. **Documentation drift (DOC-001, P2)**: README status still describes Phase 2.2/121-case results and
   `docs/PHASE_STATUS.md` older "Next steps" still says Phase 2 is not started.

## Manual GUI acceptance (`NOT CHECKED`, `BLOCKED`)

The 20-step manual checklist in `16_MANUAL_GUI_ACCEPTANCE_CHECKLIST.md` is **NOT RUN / BLOCKED**; the
user deferred it on 2026-12-28. No manual step is marked PASS. Automated Tk tests cover many behaviours
but are not a substitute for the user-run checklist (startup/model status, live streaming, Stop/Clear,
all three languages, mode switch, verification cards, approve/deny/close/Escape/expiry, planning and
approval cancellation, clarification follow-up, low-memory message, resize, close during task).

## Accessibility and visual review limits

Keyboard defaults on the approval dialog are safe (Deny default, Enter/Escape deny). No manual
contrast, font-scaling, screen-reader or high-DPI check was performed. No visual screenshot review was
part of this read-only audit. Dark theme values exist in `ui/theme.py` but were not manually inspected.

## Verdict

Automated UI: **PASS OFFLINE**. Manual GUI acceptance: **BLOCKED / NOT CHECKED**. Overall UI/UX:
**PARTIAL / CONDITIONAL** due to stale copy, clarification wording and missing manual evidence.
