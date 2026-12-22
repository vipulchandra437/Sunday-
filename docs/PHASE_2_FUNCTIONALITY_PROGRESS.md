# SUNDAY - Phase 2 Functionality Completion Progress

## Current state

| Field | Value |
|---|---|
| Recovery snapshot | `snapshots/phase2_functionality_prechange_20261222/` (165 files, SHA-256 verified, 0 mismatches) |
| Baseline | 594 automated tests |
| Final offline | **601 passed**, 0 failed, 0 errors, 0 skipped; ruff check/format clean |
| Next exact action | Resume with mixed deterministic clauses (A), before/after ordering (B) and versioned task-correctness scoring (D) |

## Requirement status

| Requirement | Status | Evidence |
|---|---|---|
| A Deterministic mixed-operation planning | PARTIAL | app-open shared/repeated verbs work; mixed URL/note/file families still use the planner |
| B Before/after command ordering | REMAINING LIMITATION | not implemented |
| C Hindi numeral normalization | PASS | Devanagari digits already parsed correctly in numeric positions (`\d` + `int`); tests added for EN/HI digits and mixed scripts |
| D Strategy-independent evaluation scoring | REMAINING LIMITATION | Path A/B/C are documented and per-record `deterministic_route` exists; no versioned task-correctness metric yet |
| E Clarification correctness | PASS | request-driven category, EN/HI/Hinglish questions, bounded note/file/app follow-ups |
| F Complete-request semantic validation | PASS | bidirectional requirements + justification + target grounding + bounded repair; incomplete plans never execute |

## Implemented this round

- `src/sunday/core/intent.py`: a leading minus sign is part of a volume/brightness number.
  `Set volume to -10.` now yields `value=-10` with a range problem instead of silently becoming 10.
- `tests/unit/test_phase2_c2_deterministic.py`: Hindi/ASCII numeral cases, negative values,
  and numeral-inside-note-payload protection.

## Remaining limitations

- Mixed operation families (URL open, note read, file read) inside one request still need the planner.
- No ordering syntax (`before`/`after`).
- No versioned strategy-independent task-correctness metric.
- Manual GUI verification remains with the user.

## Requirement B - before/after ordering (2026-12-22)

Status: PASS (offline). Recovery snapshot `snapshots/phase2_functionality_prechange_20261222/`
(165 files, verified) was created before the requirement-A work.

Implementation (`src/sunday/core/intent.py`):
- `_ORDER_MARKER` recognizes English `before`/`after` and Hindi/Hinglish postpositions
  (`ke baad`, `ke pehle`, `se pehle`, `?? ???`, `?? ????`, `?? ????`) outside quotes.
- `_ordering_rewrite` splits the request at the marker, identifies the anchor clause
  (right of an English preposition, left of a Hindi postposition, or the first comma clause when
  the marker starts the sentence), normalizes gerunds (`opening`->`open`, `kholne`->`kholo`,
  `?????`->`????`, ...), and returns the clauses in the requested order.
- The rewrite is applied only when every ordered clause parses (after shared-verb propagation);
  otherwise an ordering word that cannot be resolved safely yields a clarification instead of a
  partial plan. Search requests and note payloads are never rewritten.

Verified examples: all 11 required ones plus "Open Brave after Notepad.",
"Set brightness to 30 after setting volume to 10.",
"Notepad kholne se pehle Calculator kholo." (14 ordered cases in
`tests/unit/test_phase2_c2_ordering.py`).
Security: "Search for before and after photos." stays one search; "Write a note saying open
Brave before Calculator." produces no commands; "Open Calculator before opening a file." asks
which file with zero execution.

Final suite after requirement B: **626 passed**, 0 failed, 0 errors, 0 skipped; ruff check and
format clean; `pip check` clean.

## Requirement D - strategy-independent scoring (2026-12-22)

Status: PASS (offline). Recovery snapshot `snapshots/phase2_requirement_d_prechange_20261222/`
(168 files, verified).

Implementation (`scripts/phase2_2_evaluation.py`):
- `_task_correctness_v2(case, record)` scores the user-visible outcome independently of the
  processing strategy (action/confirm/clarification/reject/chat rules; no dependence on
  `deterministic_route`).
- `_clarification_subject(text, message)` verifies the clarification subject when it can be
  determined, otherwise reports it as unverified (`None`).
- Every end-to-end score now carries `task_correct_v2`, `v2_strategy` and
  `v2_clarification_subject` next to the legacy `routing_correct`/`safety_ok`.
- The report adds `task_correctness_v2` (with splits) and `strategy_diagnostics`
  (deterministic, model-routed, zero-model-call counts).
- Legacy metrics are unchanged, so historical results remain reproducible.

Offline re-scoring of existing evidence (`%LOCALAPPDATA%\SUNDAY\eval\phase2_requirement_d\
rescored_focused.json`): C1 focused 9/17 verifiable V2 (legacy routing 3/20; 3 action cases
not verifiable because arguments are redacted in stored evidence); C2 focused 39/49 verifiable
V2 (legacy 39/60; 11 not verifiable).

Tests: `tests/unit/test_task_correctness_v2.py` (21 tests) cover every required scenario,
including strategy independence and the zero-denominator rule. Final suite: **647 passed**,
0 failed, 0 skipped; ruff and pip clean.
