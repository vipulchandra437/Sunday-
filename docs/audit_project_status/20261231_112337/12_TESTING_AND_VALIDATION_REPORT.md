# 12_TESTING_AND_VALIDATION_REPORT.md

## Commands run in this audit (VERIFIED)

1. `.venv/Scripts/python.exe -m pip check` -> `No broken requirements found.`
2. `.venv/Scripts/python.exe -m ruff check src tests` -> `All checks passed!`
3. `.venv/Scripts/python.exe -m ruff format --check src tests` -> `116 files already formatted`
4. `.venv/Scripts/python.exe -m pytest --collect-only -q -m "not live"` -> 1085 tests collected
5. `.venv/Scripts/python.exe -m pytest --junitxml=<path>` x3 (three consecutive full offline runs)

## Results

| Run | Tests | Failures | Errors | Skipped | Wall | Exit |
|---|---:|---:|---:|---:|---:|---:|
| audit_run1 | 1085 | 0 | 0 | 0 | 28.8 s | 0 |
| audit_run2 | 1085 | 0 | 0 | 0 | 27.2 s | 0 |
| audit_run3 | 1085 | 0 | 0 | 0 | 27.4 s | 0 |

Evidence: `evidence/audit_run1.xml`, `evidence/audit_run2.xml`, `evidence/audit_run3.xml`, `evidence/audit_run1.txt`, `evidence/audit_run2.txt`, `evidence/audit_run3.txt`, `evidence/audit_collect_offline.txt`.

JUnit XML confirm: `tests="1085" failures="0" errors="0" skipped="0"` for each run.

## Coverage
Coverage reporting: NOT RUN (pytest-cov is not installed in the project venv; no dependency installation performed).
