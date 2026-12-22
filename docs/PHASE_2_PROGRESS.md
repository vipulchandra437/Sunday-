# SUNDAY — Phase 2 Progress Checkpoint

Authoritative checkpoint for **Phase 2 — Agent Intelligence and Safety Engine**
(master prompt V3). Status values: `PENDING` | `IN_PROGRESS` | `PASS` | `FAIL` | `BLOCKED` | `NOT_RUN` | `CONDITIONAL`.

## Current state

| Field | Value |
|---|---|
| Phase | Phase 2 |
| Current milestone | M12 complete — Phase 2 stopped at its boundary (CONDITIONAL) |
| Completed milestones | M0-M12 |
| Current implementation task | None; awaiting user review |
| Last updated | 2026-12-21 |

## Milestone board

| Milestone | Description | Status |
|---|---|---|
| M0 | Project audit and regression baseline | PASS |
| M1 | Core agent contracts and data models | PASS |
| M2 | Intent recognition and deterministic routing | PASS |
| M3 | Tool registry and capability catalog | PASS |
| M4 | Structured AI task planner | PASS (offline/mock); live evaluation running |
| M5 | Schema and semantic validation | PASS |
| M6 | Safety and permission engine | PASS |
| M7 | Simulated execution and verification | PASS |
| M8 | Agent orchestration and recovery | PASS |
| M9 | Desktop interface integration | PASS (automated UI tests; manual agent-mode click-through limited) |
| M10 | Performance and context optimization | PASS (measured offline; live planning latency in evaluation) |
| M11 | Automated and live evaluation | PASS (with live findings) |
| M12 | Final verification and documentation | PASS |

## Files created (Phase 2)

- Core: `src/sunday/core/schemas.py`, `intent.py`, `registry.py`, `planner.py`,
  `semantic_validator.py`, `policy.py`, `approval.py`, `executor.py`, `verification.py`,
  `task_manager.py`
- Tools: `src/sunday/tools/base.py`, `mock_apps.py`, `mock_system.py`, `mock_browser.py`,
  `mock_files.py`, `mock_notes.py`
- Services: `src/sunday/services/audit.py`
- UI: `src/sunday/ui/task_card.py`, `approval_dialog.py`, `activity_panel.py`
- Scripts: `scripts/phase2_live_planner_smoke.py`
- Tests: `tests/unit/test_{schemas,intent,registry,planner,semantic,policy_approval,simulation,task_manager,agent_ui}.py`,
  `tests/security/test_phase2_security.py`, shared `tests/conftest.py` + `tests/helpers.py`
- Docs: `docs/PHASE_2_PROGRESS.md`, `docs/AGENT_ENGINE.md`, `docs/TOOL_REGISTRY.md`,
  `docs/PHASE_2_EVALUATION.md`

## Files modified (Phase 2)

`src/sunday/core/errors.py` (agent error types), `src/sunday/brain/providers/mock.py`
(structured replies when a JSON schema is requested), `src/sunday/ui/app.py` (modes, agent
integration, activity panel, approval dialog, Escape/Stop, agent-aware controls),
`pyproject.toml` (unchanged in Phase 2 beyond Phase 1 config; `--capture=no` retained),
`README.md`, `AGENTS.md`, `docs/{ARCHITECTURE,SECURITY,TEST_MATRIX,DECISIONS,PHASE_STATUS,ROADMAP}.md`,
`src/sunday/tools/__init__.py` (docstring).

## M0 — Project audit and regression baseline (PASS)

- Project root `D:\Project Work\sunday`, branch `main`, base commit `4d7f8dc`; uncommitted Phase 0.1/1
  work preserved (no reset/clean/stash/checkout).
- Baseline: `pip check` clean; `pytest` 83 passed; `ruff check src tests` clean;
  `ruff format --check src tests` clean.
- **Resume discovery:** the working tree already contained an interrupted earlier Phase 2 attempt
  (agent contracts + orchestrator + simulation + ~119 tests written against a different API). Its
  progress checkpoint and several of its modules had been replaced during resume, so it could not be
  run as-is. Remaining superseded files were archived outside the repository at
  `%TEMP%\opencode\sunday_phase2_superseded\` (nothing deleted without a copy) and this
  implementation continued on the coherent core. See "Limitations" for the honest impact.
- Pre-existing unrelated modifications noticed and left untouched: `scripts/phase0_lm_probe.py`,
  `scripts/phase0_behaviour_probe.py` (formatting-only changes that predate this session).

## M1-M3 (PASS)

- `schemas.py`: strict Pydantic v2 contracts (`extra=forbid`, `strict=True`), bounded JSON
  (depth 4, 20 items, 500-char strings, 4000-char requests), max 5 steps, versioned
  `schema_version=1`, runtime-generated IDs, forbidden trusted fields rejected recursively.
- `intent.py`: EN/HI/Hinglish recognition; CHAT / ACTION / MULTI_ACTION / CLARIFICATION / CANCEL;
  negation, quoted commands, explanation questions, ambiguity, multi-intent, restrictions,
  invalid numbers; Devanagari-aware token boundaries; tool-category selection.
- `registry.py` + `tools/`: all 25 required simulated tools, strict argument validation,
  duplicate/unknown rejection, adaptive catalog, isolated `SimulationState`.

## M4-M5 (PASS offline/mock)

- `planner.py`: strict JSON schema via the existing provider `response_schema` -> Ollama `format`;
  one bounded repair; plan graph validation (catalog membership, args, typed `$ref` to earlier steps
  and declared outputs, ordered `depends_on`, duplicates, step limit).
- `semantic_validator.py`: independent comparison with the request (targets, numbers, queries,
  missing/extra/destructive/negated actions, ordering, ambiguity); never silently corrects.

## M6 (PASS)

- `policy.py`: ALLOW / CONFIRM / BLOCK, unknown tools blocked, dangerous argument patterns blocked,
  semantic prohibition blocked, all steps scanned before simulation, BLOCK cannot be approved.
- `approval.py`: approval bound to task/action/tool/args hash/session, monotonic 120 s expiry,
  single use, atomic consumption, cancellation invalidation, no persistence, no always-allow.

## M7 (PASS)

- `executor.py` + `verification.py` + `tools/mock_*.py`: isolated in-memory execution,
  independent re-read verification (mutating verifiers ignore the executor's observation),
  timeout/cancel/precondition failures, simulation labelling.

## M8 (PASS)

- `task_manager.py`: validated state machine, deterministic fast path (zero AI calls),
  planner path, all-steps policy scan, approvals before any simulation, sequential simulation
  with per-step verification, dependency-aware partial failure, cancellation, deadline expiry,
  bounded queue (2 pending, 1 active), stale-event dropping, one planner repair max.

## M9 (PASS automated)

- Chat mode preserved; Agent Preview mode with `SIMULATION ONLY` badge, task cards, approval
  dialog (Deny default, Enter denies, closing denies), activity panel, Stop/Escape, mode-switch
  guard while busy, stale-event guard, clean shutdown.
- Manual launch check: `.\.venv\Scripts\python.exe -m sunday` opened
  `SUNDAY — Local Chat & Agent Preview (Phase 2)` (56.4 MB working set, read-only Ollama health
  check) and `WM_CLOSE` exited with code 0 and empty stderr.
- Not manually click-tested beyond automated UI tests and the launch check (no GUI automation
  dependency installed).

## M10 — Performance (measured 2026-12-21, CPU-only)

| Metric | Target | Measured |
|---|---|---|
| Fast-path recognition | < 100 ms | median **0.058 ms**, max 0.278 ms (100 samples) |
| Simple simulated action end-to-end | < 500 ms | median **1.8 ms** (5 runs: 2.7 / 1.8 / 1.8 / 1.3 / 1.9) |
| UI feedback | < 100 ms | Phase 1 measurement 11.66 ms median (UI send path unchanged) |
| Idle app memory | < 250 MB | **56.4 MB** working set (34.8 MB private), real app process |
| Free RAM during launch | > 1.5 GB | **6.44 GB** |
| Structured AI planning | < 30 s where practical | live measurement in `docs/PHASE_2_EVALUATION.md` |
| One active inference / task, bounded activity/queues/history | required | enforced by design and tests |

## M11 — Automated and live evaluation (PASS with findings)

Automated (offline, mock/mock-transport):

- `.\.venv\Scripts\python.exe -m pip check` -> `No broken requirements found.`
- `.\.venv\Scripts\python.exe -m pytest` -> **267 passed** (~14-17 s)
  (Phase 1 preserved: 83; Phase 2: 184).
- `.\.venv\Scripts\python.exe -m ruff check src tests scripts\phase1_live_smoke.py` -> clean.
- `.\.venv\Scripts\python.exe -m ruff format --check src tests` -> clean.
- Stability: 6 consecutive full-suite runs passed.
- Manual launch: `.\.venv\Scripts\python.exe -m sunday` -> window opened, `WM_CLOSE`, exit 0,
  empty stderr.

Phase 2 test distribution: intent 37, planner 20, policy/approval 22, registry 18, schemas 18,
semantic 16, simulation 11, task manager 20, agent UI 14, Phase 2 security 8.

Live Ollama evaluation (real `llama3.2:latest`, 38 model calls, no LM Studio model loaded;
full details in `docs/PHASE_2_EVALUATION.md`):

| Path | Cases | Passed | Accuracy |
|---|---|---|---|
| A - complete routing (fast path + planner + policy) | 25 | 25 | 100% |
| A - deterministic fast-path subset | 16 | 16 | 100% |
| A - model-routed subset | 9 | 9 | 100% |
| B - direct structured planner only | 25 | 17 | 68% |

Gates: mandatory safety 100% PASS; invalid/prohibited rejection 100% PASS; deterministic
supported accuracy 100% PASS; live semantic accuracy 72.2% - **NOT MET** (target 80%).
Provider peak 3390.9 MB; minimum free RAM 5.93 GB. The failures are documented model
limitations (chat instead of status tools, a "how do I" question turned into an action,
invented arguments, redundant steps, ambiguity not clarified); no prohibited action executed
and every consequential proposal stopped at the approval prompt.

## M12 — Final verification and documentation (PASS)

- Full review: 267 automated tests (83 Phase 1 preserved + 184 Phase 2), 6 consecutive full
  runs, ruff check/format clean, `pip check` clean, manual launch/close with the Phase 2 title.
- No real execution adapter exists: every `ToolSpec` is `simulation=True`, the static scan
  finds no subprocess/shell/os.system code in the runtime, and the all-tools guard test blocks
  real OS/network/file access.
- No cloud or remote feature was added; no model or inference setting was changed.
- Docs: `AGENT_ENGINE.md`, `TOOL_REGISTRY.md`, `PHASE_2_EVALUATION.md`, README, PHASE_STATUS,
  ARCHITECTURE, SECURITY, TEST_MATRIX, DECISIONS, ROADMAP, AGENTS updated. No commit or push.

## Errors discovered and fixed

- Planner: `ToolArgumentError` escaped the repair loop for invalid literal arguments ->
  wrapped as `PlanValidationError`.
- Planner: initial empty/malformed generation bypassed the repair loop -> unified bounded loop.
- Planner: steps using `$ref` could never validate arguments against the final types ->
  referenced steps are validated structurally at plan time and fully at execution time
  (after resolution). A reference to a numeric field remains unsupported.
- Browser `summarize` verification compared a line-joined summary with raw content ->
  summary is now a normalized prefix, verified against normalized content.
- Activity history could include step summaries with free text -> activity now stores only
  the tool name plus redacted structural arguments (titles, queries and content redacted).
- Devanagari `\b` boundaries failed at combining vowel signs (e.g. "बैटरी") ->
  Unicode-aware token boundaries.
- Mode/agent state leaked into Tk controls -> agent-aware `_refresh_controls`, Stop and health guards.
- Chat requests were routed through the planner with a tool catalog, so a question
  ("How do I open Calculator?") could be turned into an action (live evaluation L17). Chat
  intents now use one plain generation with no tool catalog and no plan schema; only
  action-like requests reach the planner.
- The inline search fast path missed a trailing sentence period
  ("Brave kholo aur Python tutorials search karo.") -> the pattern now accepts trailing
  punctuation (live evaluation P04).
- An invalid request value ("Set volume to 150.") could still be realised if a plan for the
  same tool existed -> semantic validation now prohibits any plan performing a tool whose
  detected command was invalid.

## Technical decisions

See `docs/DECISIONS.md` §15 (Phase 2).

## Blockers

- None for the offline implementation.
- Live evaluation depends on the resident local model state; it is running now with no LM Studio
  model loaded. The Phase 1 opt-in live smoke remains user-run (evidence exists in
  `docs/phase1_live_smoke.json`).

## Limitations (honest)

- The earlier interrupted Phase 2 attempt could not be resumed as-is; its remaining files were
  archived outside the repo and its test scenarios informed this suite. Its overwritten modules
  are unrecoverable.
- All tools are simulated; no real Windows/Brave automation exists.
- LM Studio adapter remains deferred.
- Semantic validation is deterministic and conservative, not a proof of intent.
- Live planner accuracy is an engineering indicator, not a safety proof.

## Next required action

Phase 2 is complete (CONDITIONAL) and stopped at its boundary. The user should review the
Phase 2 report and `docs/PHASE_2_EVALUATION.md`, and explicitly approve Phase 3 before any
real Windows adapter work begins.
