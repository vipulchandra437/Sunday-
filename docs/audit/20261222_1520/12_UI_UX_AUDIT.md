# UI/UX Audit

Reviewed `src/sunday/ui/{app,task_card,approval_dialog,activity_panel,theme}.py` and the Tk tests. No manual click-through was performed; that distinction is kept below.

## Code-reviewed behaviour (automated Tk tests exist)
- Two modes: Chat and Agent Preview; the simulation badge and hints switch with the mode.
- Streaming chat with Stop; Clear; error inline messages; retry keeps the draft.
- Agent task cards with `SIMULATION ONLY`, step counters and verified/pending status.
- Approval dialog: Approve Once / Deny, Deny is the default, Enter denies, close/Escape deny, expiry label.
- Activity panel with redacted records.
- Resize and clean shutdown covered by tests.
- Low-memory note and clarification follow-up covered by tests.

## Visually verified
Nothing in this audit. No screenshots or manual interaction were available.

## UX concerns
| Concern | Impact | Recommendation |
|---|---|---|
| Chat replies can assert an action happened (CLAIM-001) | User may believe something ran | Mark chat text clearly and never claim actions |
| Partial completion message ("Partially completed...") | Understandable but could explain which step failed | Include the failed step and the reason |
| Clarification questions can be generic | User does not know what is missing | Prefer request-derived questions (C1 improved this) |
| Unsupported requests answered conversationally | User may expect the action | Explicit unsupported message |
| Approval expiry is only a static label | User may miss it | Optional countdown (not required) |

## Manual verification checklist
See `16_MANUAL_GUI_ACCEPTANCE_CHECKLIST.md` (20 items) - NOT_RUN.

## Verdict
The interface is functional, consistent and honest about simulation; the main UX risk is
truthfulness of chat claims and clarity of partial failures.
