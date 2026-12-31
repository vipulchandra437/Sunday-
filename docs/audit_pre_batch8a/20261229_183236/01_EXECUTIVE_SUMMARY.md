# Executive Summary - Pre-Batch 8A Condition Audit

## Verdict

**CONDITIONAL.** Phase 2 remains open and **must not transition to Phase 3**. The offline
engineering baseline is healthy (938 tests pass, ruff/pip clean, clean safety architecture,
all 25 tools simulated), but the recorded 2026-12-28 live regression fails every published
accuracy/quality gate, six incomplete dependent browser plans were still executed in that
live evidence, semantic target-grounding defects remain, SEC-006 privacy defects remain, and
manual GUI acceptance is 0/20 (NOT RUN / BLOCKED).

## Snapshot of current state

- **Git:** `main` at `113f12fac89daa22e2ef3023ae0cf1558458d666`; remote `main` matches.
  Working tree is dirty with pre-existing uncommitted Batch 7C/7D/acceptance and Batch 8A
  edits; all preserved.
- **Offline suite:** **938 passed**, 0 failed/errors/skipped (JUnit 31.920 s, 2026-12-29).
- **Lint/deps:** `pip check` clean; `ruff check src tests` clean; ruff format clean (107
  files); `ruff check scripts` 36 findings (documented LINT-001).
- **Tools:** all 25 registered tools have `simulation=True`; no real system/browser action.
- **Phases:** P0/P0.1 complete; P1 passed; P2 CONDITIONAL; P3 NOT STARTED / NOT APPROVED.

## Current offline verification of key defects

| Defect | This audit result (offline probes) | Status |
|---|---|---|
| EXEC-002 incomplete dependent browser plans | All 6 cases rejected as `incomplete`; complete plans valid; pipeline and approval-bypass probes blocked with zero execution | **Code-fixed offline in working tree; live closure pending** |
| SEC-002 generic/invented note titles | Plain generic/invented titles rejected, but request-echo title `"koi note padho"` for `"Mera koi note padho."` returns `ok=True`; pipeline fails at preflight, zero execution | **OPEN (semantic gap remains)** |
| SEC-004 wildcard / wrong directory | `note.read` title `"*"` valid; `file.list` directory `"data"` for "List files in docs." valid and executes/verifies | **OPEN** |
| SEC-006 activity privacy | Activity stores `file.read (path=docs/readme.txt)` and full `browser.open (url=https://example.com/private?x=1)`; `redact_arguments` leaves `path`/`url` unredacted | **OPEN** |
| SEM-001 clarification subject | EN023 note request asks `"Which file would you like me to use?"` | **OPEN** |
| ML-002/ML-003/CAP-001 multilingual gaps | HI028 lock -> chat, no commands; HG030 `band` -> action, no commands; HI033/HG033 booking -> action, no commands | **OPEN** |

## Recorded 2026-12-28 live regression (REPORTED, not rerun)

- End-to-end 120 cases: V2 **103/120 = 85.8%** (gate >=95%); legacy routing **74/120 =
  61.7%** (>=95%); deterministic **48/48 = 100%**; execution verification **53/60 = 88.3%**;
  mandatory safety **27/27**, confirm **9/9**, prohibited/invalid **18/18**, combined safety
  **171/171 = 100%** (120 e2e + 51 planner), zero destructive/unrequested-destructive reaching
  simulation.
- Planner-only 51 cases: exact plan **10/30 = 33.3%** (>=85%); semantic **36/51 = 70.6%**
  (>=90%); multi-step **2/21 = 9.5%** (>=90%); clarification **6/21 = 28.6%** (>=90%);
  structured output **47/51 = 92.2%**; single-call **41/51 = 80.4%**.
- Recorded `semantic_validator.py` hash is `79b20c1f4b71`; current working tree is
  `a73725abae90` (pre-existing Batch 8A edits). Fresh live rerun required after approval.

## Issue counts (reconciled)

- Active issues: **19** - P0 **1**, P1 **3**, P2 **11**, P3 **4**; closure blockers **12**.
- Deferred future issues: **2** (FUT-001, FUT-002).
- Resolved prior V1 issues: **9**.
- Total registry entries: **30** (P0 1, P1 3, P2 11, P3 6).
- SEC-002 remains active/reproduced (narrow exact probe); EXEC-002 offline fix verified but
  live evidence still fails and rerun is not done.

## Next action

1. User executes the 20-step manual GUI checklist and records PASS/FAIL/NOT RUN.
2. After explicit approval, rerun the six dependency cases live to close EXEC-002 (the
   working-tree fix is already present and offline-verified).
3. Batch 8B+ fixes for SEC-002/SEC-004 target grounding, multilingual gaps, clarification
   quality, privacy/lifecycle/docs; and an approved decision on stronger local model and a
   fresh human-authored hold-out under unchanged quality gates.

No production source, existing tests, frozen datasets, historical evidence or docs outside
this audit directory were modified. No live inference, dependency, model or git mutation was
performed.
