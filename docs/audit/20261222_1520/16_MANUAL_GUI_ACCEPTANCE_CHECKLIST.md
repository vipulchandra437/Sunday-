# Manual GUI Acceptance Checklist

> **2026-12-28 status: all 20 steps NOT RUN / BLOCKED.** The user deferred this checklist on
> 2026-12-28. Automated Tk tests are not a substitute; no step is marked PASS. See
> `docs/PHASE_2_FINAL_ACCEPTANCE_REPORT.md`.

Mark each row PASS / FAIL with the observed result. Automated Tk tests are **not** a substitute.

| # | Action | Expected result | Actual result | Status |
|---|---|---|---|---|
| 1 | Launch `.\.venv\Scripts\python.exe -m sunday` | Window opens; Ollama status shown | | |
| 2 | Chat mode: send "Hello" in English | Streamed reply, no tools | | |
| 3 | Send "नमस्ते" (Hindi) | Devanagari renders and replies | | |
| 4 | Send "Mera RAM usage kitna hai?" (Hinglish) | Reply; deterministic status path | | |
| 5 | Press Stop during a long reply | Generation stops; next message works | | |
| 6 | Clear Chat | Transcript cleared; app responsive | | |
| 7 | Switch to Agent Preview | "SIMULATION ONLY" badge; activity panel | | |
| 8 | Send "Open Calculator" | One-step card; verified; calculator in simulation | | |
| 9 | Send "Open Calculator and open Notepad" | Step 1/2 and 2/2 | | |
| 10 | Send "Delete a test note", press Approve Once | Approval dialog; simulated deletion | | |
| 11 | Repeat and press Deny | Blocked; nothing deleted | | |
| 12 | Repeat and close the dialog (X) | Denied | | |
| 13 | Repeat and press Escape | Denied | | |
| 14 | Leave the dialog open past expiry, then approve | Nothing executes | | |
| 15 | Cancel during planning (Stop) | Cancelled cleanly | | |
| 16 | Cancel during approval (Stop) | Dialog closes; simulation unchanged | | |
| 17 | "Open it." then "Calculator." | Clarification follow-up completes | | |
| 18 | Force low memory (open other apps) and send a planner request | Clear low-memory message; no inference | | |
| 19 | Resize the window to minimum and maximum | Widgets remain usable | | |
| 20 | Close the window during a running task | Exits without hanging | | |

Notes: record the exact build/commit, date and free RAM for each run. A FAIL needs the message
text and the simulation state before/after.
