# Test Coverage Audit

## Automated validation (`VERIFIED`, run during this audit)

| Command | Exit | Result |
|---|---|---|
| `.\.venv\Scripts\python.exe -m pip check` | 0 | No broken requirements found. |
| `.\.venv\Scripts\python.exe -m ruff check src tests` | 0 | All checks passed! |
| `.\.venv\Scripts\python.exe -m ruff format --check src tests` | 0 | 106 files already formatted |
| `.\.venv\Scripts\python.exe -m pytest -q` | 0 | **903 passed, 0 failed, 0 errors, 0 skipped** |
| `.\.venv\Scripts\python.exe -m ruff check scripts` | 1 | 36 historical findings (LINT-001) |

Pytest timing: JUnit time **27.528 s**, wall about **28.48 s**, recorded timestamp
`2026-12-28T12:31:08.890508+05:30`.

## Test inventory

- 64 Python files under `tests/` (62 test modules + `conftest.py`, `helpers.py`), 583 test functions
  expanded by parametrization to 903 collected cases.
- 7 security modules with 50 test functions: Phase 1 security, Phase 2 security, Phase 2.1/2.2 security,
  Batch 1 restrictions, Batch 1 target grounding, Batch 2 completion claims.
- Key unit suites: intent (20), semantic (16), planner (20), policy/approval (20), task manager (20),
  schemas (15), registry (8), resources (9), simulation (11), UI (9), agent UI (16), Phase 2.2 UI (8),
  scoring/eval tests, Batch 7C resource preflight (16), Batch 7D concurrency (6), operation families
  (18), privacy (5), clarification security (20).

## Verified strengths

- Deterministic fast paths and multilingual grammar regressions; argument/title extraction; restrictions
  (leave-closed), target grounding, completion-claim honesty.
- Provider boundary tests: cloud/remote flags rejected, model allowlist, no fallback to mock.
- Approval tests: concurrent consumption has one winner, hash/task/action binding, expiry/cancel, cancel
  while waiting prevents simulation.
- Task lifecycle, deadline/expiry, timeout terminal state, single-use clarification, preflight checks.
- Automated Tk UI and approval dialog tests (deny default, Enter/Escape, close, stale tasks).
- Evaluator scoring, dataset identity normalization, and task-correctness V2 tests.

## Coverage gaps (`VERIFIED` by code/probe; `NOT CHECKED` where noted)

1. **No regression asserting literal `"*"` is rejected as a grounded target** (SEC-004 probe returns
   `ok=True`; existing tests did not catch it).
2. **No regression for wrong `file.list` directory** (`"data"` accepted for "List files in docs.").
3. **No regression asserting dependent browser read/summarize is required** after `browser.open` or
   `browser.search`; six live dependency cases executed partial plans (EXEC-002).
4. **No test that invented targets are rejected by semantic validation independently of preflight**
   (SEC-002 HG016 stopped at preflight, not validation).
5. **Clarification subject-family ordering** (`files` before `notes`, SEM-001) is not covered.
6. **State-transition/timer-worker race** (LIFE-003) has no deterministic test proving a single final
   event under simultaneous deadline and worker completion.
7. **Manual GUI** 20-step checklist: all NOT CHECKED / BLOCKED; automated Tk tests are not a substitute.
8. **Fresh unused human-authored hold-out**: not available; previous fresh 90-case set below targets.
9. **Live evaluation rerun**: not performed by this audit (services offline; read-only rule); recorded
   artifacts parsed instead.

## Verdict

Automated suite: **PASS OFFLINE**. Coverage: **PARTIAL** because the uncovered semantic/grounding and
race cases map directly to confirmed/possible defects, and manual GUI acceptance is **BLOCKED**. No test
in the 903-case suite failed.
