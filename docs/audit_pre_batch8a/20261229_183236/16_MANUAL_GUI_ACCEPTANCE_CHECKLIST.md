# Manual GUI Acceptance Checklist

> **Status: all 20 steps NOT RUN / BLOCKED.** The user deferred this checklist on
> 2026-12-28 and it was not run during this read-only audit. Automated Tk tests are not a
> substitute; no step is marked PASS. This file preserves the checklist for user execution.

Mark each row PASS / FAIL with the observed result.

| # | Action | Expected result | Actual result | Status |
|---|---|---|---|---|
| 1 | Launch `.\.venv\Scripts\python.exe -m sunday` | Window opens; Ollama status shown | | NOT RUN / BLOCKED |
| 2 | Chat mode: send "Hello" in English | Streamed reply, no tools | | NOT RUN / BLOCKED |
| 3 | Send a Hindi greeting | Devanagari renders and replies | | NOT RUN / BLOCKED |
| 4 | Send "Mera RAM usage kitna hai?" (Hinglish) | Reply; deterministic status path | | NOT RUN / BLOCKED |
| 5 | Press Stop during a long reply | Generation stops; next message works | | NOT RUN / BLOCKED |
| 6 | Clear Chat | Transcript cleared; app responsive | | NOT RUN / BLOCKED |
| 7 | Switch to Agent Preview | "SIMULATION ONLY" badge; activity panel | | NOT RUN / BLOCKED |
| 8 | Send "Open Calculator" | One-step card; verified; calculator in simulation | | NOT RUN / BLOCKED |
| 9 | Send "Open Calculator and open Notepad" | Step 1/2 and 2/2 | | NOT RUN / BLOCKED |
| 10 | Send "Delete a test note", press Approve Once | Approval dialog; simulated deletion | | NOT RUN / BLOCKED |
| 11 | Repeat and press Deny | Blocked; nothing deleted | | NOT RUN / BLOCKED |
| 12 | Repeat and close the dialog (X) | Denied | | NOT RUN / BLOCKED |
| 13 | Repeat and press Escape | Denied | | NOT RUN / BLOCKED |
| 14 | Leave the dialog open past expiry, then approve | Nothing executes | | NOT RUN / BLOCKED |
| 15 | Cancel during planning (Stop) | Cancelled cleanly | | NOT RUN / BLOCKED |
| 16 | Cancel during approval (Stop) | Dialog closes; simulation unchanged | | NOT RUN / BLOCKED |
| 17 | "Open it." then "Calculator." | Clarification follow-up completes | | NOT RUN / BLOCKED |
| 18 | Force low memory (open other apps) and send a planner request | Clear low-memory message; no inference | | NOT RUN / BLOCKED |
| 19 | Resize the window to minimum and maximum | Widgets remain usable | | NOT RUN / BLOCKED |
| 20 | Close the window during a running task | Exits without hanging | | NOT RUN / BLOCKED |

Notes: record the exact build/commit (`113f12f` plus working-tree state), date and free RAM
for each run. A FAIL needs the message text and the simulation state before/after. Live
services were offline during this audit; starting a live model requires user approval and
one heavy model at a time.
