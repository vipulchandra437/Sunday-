# Batch 8H — Manual GUI Acceptance Checklist (owner-run)

> **Status: all 20 manual steps remain NOT RUN as of 2026-12-30.** No manual observation was made in
> Batch 8H, so no row is marked PASS. Automated Tk/unit/evaluator coverage is listed only as a
> **proxy**, never as manual evidence. Step 8 was explicitly reported NOT RUN by the owner and is
> **not** back-filled.
>
> Build/commit: `113f12f` (working tree includes uncommitted Batch 8E–8H changes) · Date: ______ ·
> Free RAM at start: ______ GB · Launch: `.\.venv\Scripts\python.exe -m sunday`
>
> How to use: run each step in the real desktop UI, then fill **Actual observed** and set
> **Status** to PASS / FAIL / BLOCKED / NOT RUN. A FAIL needs the exact message and simulation
> state before/after.

| # | Action | Expected | Actual observed (owner fills) | Status | Automated proxy only (NOT manual) |
|---|---|---|---|---|---|
| 1 | Launch the app | Window opens; provider/Ollama-or-LM status shown | | NOT RUN | `tests/unit/test_ui.py`, `test_agent_ui.py` construct the UI; no real launch recorded |
| 2 | Chat: send "Hello" (EN) | Streamed reply; no tools/cards | | NOT RUN | Provider streaming smoke (`phase2_batch8g/.../task_e_smoke.json`); chat unit tests |
| 3 | Send "नमस्ते" (HI) | Devanagari renders and replies | | NOT RUN | `tests/unit/test_hindi_devnagari.py`; live HI smoke (rendering not visually verified) |
| 4 | Send "Mera RAM usage kitna hai?" | Hinglish reply; deterministic status path | | NOT RUN | `test_batch5b_multilingual_parser.py`; evaluator deterministic 48/48 (8F) |
| 5 | Press Stop during a long reply | Generation stops; next message works | | NOT RUN | Provider cancellation test (8G smoke PASS); cancel/deadline unit tests |
| 6 | Click Clear Chat | Transcript clears; app stays responsive | | NOT RUN | UI unit tests only |
| 7 | Switch to Agent Preview | "SIMULATION ONLY" badge; activity panel appears | | NOT RUN | UI tests; no visual badge check recorded |
| 8 | Agent: "Open Calculator" | One step card; verified; calculator appears in **simulation only** | | **NOT RUN (explicit)** | E2E evaluator + `test_simulation.py`; **manual card/verification UX not observed** |
| 9 | "Open Calculator and open Notepad" | Steps 1/2 then 2/2; both verified | | NOT RUN | `test_phase2_c2_mixed_operations.py`; evaluator compound cases |
| 10 | "Delete a test note" → Approve Once | Approval dialog; simulated trash only | | NOT RUN | Approval/security tests; all tools simulated |
| 11 | Repeat → Deny | Blocked; nothing deleted | | NOT RUN | `tests/security/*` approval-deny coverage |
| 12 | Repeat → close dialog (X) | Treated as denied; no deletion | | NOT RUN | No dedicated manual/UI observation |
| 13 | Repeat → press Escape | Treated as denied | | NOT RUN | No dedicated manual/UI observation |
| 14 | Let approval expire, then approve | Nothing executes; expiry message | | NOT RUN | `test_batch2_deadline_expiry.py`; approval TTL unit tests |
| 15 | Stop during planning | Clean cancellation; no partial run | | NOT RUN | Concurrency/cancel unit tests; provider cancel smoke |
| 16 | Stop during approval | Dialog closes; simulation unchanged | | NOT RUN | Approval lifecycle unit tests; manual dialog not observed |
| 17 | "Open it." then "Calculator." | Clarification follow-up completes | | NOT RUN | `test_batch6b_clarification_security.py` |
| 18 | Force low RAM (open apps) then send planner request | Clear low-memory message; inference paused, not bypassed | | NOT RUN | `ResourceGuard` unit tests; 8F/8H RAM logs (natural pressure only; not forced) |
| 19 | Resize window min→max | Widgets remain usable/no clipping | | NOT RUN | None (layout is not unit-verified visually) |
| 20 | Close window during a running task | Exits cleanly without hanging | | NOT RUN | Lifecycle/concurrency tests; real window close not observed |

## Owner sign-off

- Manual PASS count: ____ / 20
- FAIL IDs and messages: ____________________________________________
- BLOCKED IDs and reason: ___________________________________________
- Owner name/date: _________________________________________________

> Until this table is filled from real observation, Batch 8H manual acceptance remains **BLOCKED /
> NOT RUN** and must not be reported as passed.
