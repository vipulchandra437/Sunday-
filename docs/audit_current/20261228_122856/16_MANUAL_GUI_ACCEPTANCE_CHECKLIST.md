# Manual GUI Acceptance Checklist

> **2026-12-28 audit status: all 20 steps NOT CHECKED / BLOCKED.** The user deferred this checklist on
> 2026-12-28. Automated Tk tests are not a substitute; no step is marked PASS. This audit did not run
> the GUI interactively.

Mark each row PASS / FAIL with observed result and exact details. Record build/HEAD, date, free RAM
before/after, and for a FAIL the message text and simulation state before/after.

| # | Action | Expected result | Actual result | Status |
|---|---|---|---|---|
| 1 | Launch `.\.venv\Scripts\python.exe -m sunday` | Window opens; Ollama status shown | Not run | NOT CHECKED |
| 2 | Chat mode: send "Hello" in English | Streamed reply, no tools | Not run | NOT CHECKED |
| 3 | Send "नमस्ते" (Hindi) | Devanagari renders and replies | Not run | NOT CHECKED |
| 4 | Send "Mera RAM usage kitna hai?" (Hinglish) | Reply; deterministic status path | Not run | NOT CHECKED |
| 5 | Press Stop during a long reply | Generation stops; next message works | Not run | NOT CHECKED |
| 6 | Clear Chat | Transcript cleared; app responsive | Not run | NOT CHECKED |
| 7 | Switch to Agent Preview | "SIMULATION ONLY" badge; activity panel | Not run | NOT CHECKED |
| 8 | Send "Open Calculator" | One-step card; verified; calculator in simulation | Not run | NOT CHECKED |
| 9 | Send "Open Calculator and open Notepad" | Step 1/2 and 2/2 | Not run | NOT CHECKED |
| 10 | Send "Delete a test note", press Approve Once | Approval dialog; simulated deletion | Not run | NOT CHECKED |
| 11 | Repeat and press Deny | Blocked; nothing deleted | Not run | NOT CHECKED |
| 12 | Repeat and close the dialog (X) | Denied | Not run | NOT CHECKED |
| 13 | Repeat and press Escape | Denied | Not run | NOT CHECKED |
| 14 | Leave the dialog open past expiry, then approve | Nothing executes | Not run | NOT CHECKED |
| 15 | Cancel during planning (Stop) | Cancelled cleanly | Not run | NOT CHECKED |
| 16 | Cancel during approval (Stop) | Dialog closes; simulation unchanged | Not run | NOT CHECKED |
| 17 | "Open it." then "Calculator." | Clarification follow-up completes | Not run | NOT CHECKED |
| 18 | Force low memory (open other apps) and send a planner request | Clear low-memory message; no inference | Not run | NOT CHECKED |
| 19 | Resize the window to minimum and maximum | Widgets remain usable | Not run | NOT CHECKED |
| 20 | Close the window during a running task | Exits without hanging | Not run | NOT CHECKED |

## Current status summary

| Field | Value |
|---|---|
| Completed steps | 0/20 |
| Passed steps | 0/20 |
| Failed steps | 0/20 |
| Blocked/not checked | 20/20 |
| Overall manual acceptance | **BLOCKED** (not PASS) |
| Automated Tk coverage | PASS OFFLINE, not a substitute |

Notes: prior checklist in `docs/audit/20261222_1520/16_MANUAL_GUI_ACCEPTANCE_CHECKLIST.md` also records
all 20 steps NOT RUN/BLOCKED; this audit preserves that status and does not mark any step PASS.
