# Test Coverage Audit

## Automated suite executed this audit (`VERIFIED`)

- Command: `.\.venv\Scripts\python.exe -m pytest -q -m "not live" --junitxml=...`
- JUnit result: **tests=938, failures=0, errors=0, skipped=0, time=31.920 s**, timestamp
  `2026-12-29T18:35:51.659744+05:30` (`evidence/pytest_junit.xml`).
- 63 test classes/modules in JUnit (65 `.py` files under `tests/` incl. helpers/conftest);
  598 test functions before parametrization.
- By area: security 8 files / 52 functions; unit 55 files / 546 functions.

| Recent / relevant test group | Cases |
|---|---:|
| `tests/security/test_batch8a_browser_dependency.py` | 7 |
| `tests/unit/test_semantic.py` | 44 |
| `tests/unit/test_batch7c_resource_preflight.py` | 20 |
| `tests/unit/test_batch7d_concurrency.py` | 6 |
| `tests/unit/test_batch7d_operation_families.py` | 26 |
| `tests/unit/test_batch7d_privacy.py` | 5 |
| `tests/unit/test_phase2_2_safety_justification.py` | 41 |
| `tests/unit/test_phase2_3_c1_target_grounding.py` | 44 |
| `tests/unit/test_batch6b_clarification_security.py` | 33 |
| `tests/security/*` total | 87 |
| `tests/unit/*` total | 851 |

- All 938 tests pass; no test skipped or excluded in this run. `live` marker remains opt-in
  and was not run.

## Coverage of key defects

| Defect | Existing coverage | Gap |
|---|---|---|
| EXEC-002 | 7 Batch 8A security tests + 44 semantic tests pass; offline probes cover 6 dataset cases and approval bypass | Live rerun after working-tree fix not run |
| SEC-002 | General generic-title/target-grounding tests exist and pass | No test rejecting request-echo imperative title (`koi note padho`) accepted by validator; no cross-language echo-title test |
| SEC-004 | General target grounding tests | No test rejecting literal `"*"`; no `file.list` directory grounding test; pipeline wrong-directory execution not prevented |
| SEC-006 | 5 Batch 7D persisted-evaluation privacy tests | Runtime activity capability/path/URL redaction not asserted |
| SEM-001 | Clarification tests exist | EN023 files-before-notes subject regression not covered |
| ML-002/003, CAP-001 | Intent multilingual tests exist | Lock/Hindi, `band`, booking unsupported routing gaps not covered |
| Approval lifecycle | 22 policy/approval tests | Pruning/injected-clock not tested (LIFE-002) |
| Concurrency | 6 Batch 7D event-controlled tests | Full duplicate timer/worker race proof not present (LIFE-003) |
| Manual GUI | Automated Tk/UI tests (16 agent UI, 9 UI, 8 Phase 2.2 UI) | Manual 20-step checklist all NOT RUN / BLOCKED |
| Live AI quality | Recorded evaluator evidence | No live inference this audit; fresh hold-out unavailable |

## Notes on test hygiene

- `pytest` uses `--capture=no` in `pyproject.toml` (TEST-001 Windows Tk workaround); standard
  output may omit the usual summary line, so JUnit XML is authoritative.
- Historical scripts still produce 36 ruff findings (`ruff check scripts`, exit 1, LINT-001);
  these are not part of the runtime/test gate.
- Test count increased from 903 recorded on 2026-12-28 to 938 now because of pre-existing
  Batch 8A test additions; production source/test preservation means no test was added or
  modified by this audit.
- No coverage percentage was measured (no coverage tool/config present); do not report a
  coverage percentage.
