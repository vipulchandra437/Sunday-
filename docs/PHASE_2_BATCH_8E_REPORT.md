# Phase 2 Batch 8E Report - Regression Recovery and Baseline Restoration

Date: 2026-12-30

## 1. Verified project identity and Git state
- Project: `D:\Project Work\sunday`
- Repo: `https://github.com/vipulchandra437/Sunday-`
- Branch: `main` (up to date with `origin/main` per `git status`)
- Working tree: dirty (pre-existing modified/untracked files; Batch 8E added code fixes + this report/progress + run artifacts). No commit/push.

## 2. Audit documents inspected
- `AGENTS.md`
- `docs/PHASE_STATUS.md`, `docs/SECURITY.md`, `docs/TEST_MATRIX.md`, `docs/DECISIONS.md`
- `docs/PHASE_2_BATCH_8A_REPORT.md`, `docs/PHASE_2_BATCH_8B_REPORT.md`, `docs/PHASE_2_BATCH_8D_LMSTUDIO_REPORT.md`, `docs/PHASE_2_BATCH_8D_QWEN3_PROGRESS.md`
- `docs/QWEN3_INTEGRATION_GUIDE.md`, `Phase2_Final_Validation_Recovery_Report.md`

## 3. Recovery snapshot and manifest verification
- Snapshot: `recovery_snapshot_init3/` (created before further edits in this session)
- Manifest: `recovery_snapshot_init3/manifest.sha256.json` (SHA-256 for 4 critical files: `semantic_validator.py`, `test_hindi_devnagari.py`, `test_task_correctness_v2.py`, `test_batch2_task_lifecycle.py`)

## 4. Explanation of the 434 unaccounted-for tests
- Previous report claimed: 1017 collected, 538 passed, 43 failed, 2 errors, 434 unaccounted.
- Actual cause: corrupted/interrupted pytest run (PermissionError on pytest temp dir + mixed evaluator JSON output in console), not deselection/skip.
- Evidence: clean baseline run `batch8e_baseline.xml` = **1017 tests, 954 passed, 63 failed, 0 errors, 0 skipped** (all 1017 accounted). Collection: `batch8e_collection.txt` = 1017 collected.

## 5. Exact original failing test IDs (baseline)
63 failures, 0 errors (see `batch8e_baseline.xml` / `batch8e_pytest_full.txt`):
- `tests/security/test_batch8a_browser_dependency.py` (7): all `test_incomplete_dependent_browser_plan_is_never_executed[...]` + `test_approval_cannot_bypass_incomplete_browser_plan`
- `tests/security/test_batch8a_target_grounding.py` (34): echo/generic title rejection, runtime wildcard rejection, evaluation wildcard, file.list directory grounding/ambiguity/unscoped/pipeline/canary cases
- `tests/unit/test_eval_scoring.py::test_dataset_is_large_distinct_frozen_and_offline_consistent` (1)
- `tests/unit/test_semantic.py` (21): dependent browser plan missing/wrong/reversed second step + standalone URL read/summarize + search-then-read/summarize tab

## 6. Confirmed root causes
- Browser dependency: `_requested_actions` added `browser_open` for URL+read/summarize but never required `browser_read`/`browser_summarize`; `_signature` mapped browser.summarize to browser_read. Result: incomplete open-then-read/summarize plans were accepted.
- Standalone URL read/summarize: needed browser_read/browser_summarize required but browser.open allowed as prerequisite (not required, not unrequested).
- Wildcard grounding: `_grounded_target` accepted `*` unconditionally; test/SEC-002/SEC-004 require runtime rejection and evaluation-only acceptance.
- File.list directory grounding: `file.list` missing from `_TARGET_ARGS` and signature used `path` not `directory`; no directory extraction; no ambiguity/empty-default handling.
- Request-echo titles: generic/echoed titles were not rejected by grounding.
- Hindi list cue: `लिस्ट` not recognized in list cue.
- Clarification resolver: file.read follow-up accepted chat-like multi-word greetings as file paths (broke `test_unrelated_request_clears_pending`).
- Lint: `test_hindi_devnagari.py` had improper `# noqa: F821` and unused/unsorted import (fixed).

## 7. Production and test corrections
- `src/sunday/core/semantic_validator.py`: browser_read/browser_summarize expected actions + signatures; allow browser.open as prerequisite for requested browser read/summarize; `allow_evaluation_wildcards` param threaded through `validate_plan`/`_grounded_target` (default reject); echo-title/ambiguous-dir/empty-default directory grounding; `file.list` target arg + directory signature + directory extraction; Hindi list cue `लिस्ट` added.
- `src/sunday/core/task_manager.py`: file.read clarification resolver rejects multi-word CHAT answers that do not look like file paths (prevents greeting being treated as file path).
- `tests/unit/test_hindi_devnagari.py`: removed unused `sys`, fixed import order/format, removed improper `# noqa: F821` (deleted `__main__` pytest.main block).
- `tests/unit/test_ollama_provider.py`: ruff format only.

## 8. Failing-first / regression evidence
- Baseline failures captured in `batch8e_baseline.xml` / `batch8e_pytest_full.txt`.
- Post-fix targeted verification: browser dependency + semantic browser tests passed; target grounding 55 passed; eval_scoring test passed.
- Regression found during full run: `test_unrelated_request_clears_pending` (caused by resolver tweak) fixed; then `test_pending_file_request_never_becomes_an_app_open` guarded.

## 9. Browser dependency and target-grounding results
- `tests/security/test_batch8a_browser_dependency.py`: PASS (after fix).
- `tests/security/test_batch8a_target_grounding.py`: 55 PASS (after fix).

## 10. Security regression results
- No security assertions weakened/deleted. Fixes tighten grounding (wildcard default reject, echo-title reject, ambiguous/unauthorized directory reject, incomplete browser plan blocked).

## 11. Dependency compatibility results
- Venv: `.\.venv\Scripts\python.exe -m pip check` => exit 0, `No broken requirements found.`
- System python showed unrelated protobuf conflicts (not venv); no dependency installs/removals.

## 12. Ruff lint and format results
- `.\.venv\Scripts\python.exe -m ruff check src tests` => exit 0, All checks passed.
- `.\.venv\Scripts\python.exe -m ruff format --check src tests` => exit 0 (files formatted).

## 13. Final collection count
- `pytest --collect-only -q -m "not live"` => **1017 tests collected** (8 above historical 1009; includes new regression tests present in working tree).

## 14. Three complete test-run results
| Run | tests | passed | failed | errors | skipped | rc |
|-----|------:|-------:|-------:|-------:|--------:|---:|
| batch8e_run1 | 1017 | 1017 | 0 | 0 | 0 | 0 |
| batch8e_run2 | 1017 | 1017 | 0 | 0 | 0 | 0 |
| batch8e_run3 | 1017 | 1017 | 0 | 0 | 0 | 0 |

## 15. Evidence file paths
- `batch8e_collection.txt`, `batch8e_baseline.xml`, `batch8e_pytest_full.txt`
- `batch8e_run1.xml`, `batch8e_run2.xml`, `batch8e_run3.xml`
- `recovery_snapshot_init3/manifest.sha256.json`
- `docs/PHASE_2_BATCH_8E_PROGRESS.md`, `docs/PHASE_2_BATCH_8E_REPORT.md`

## 16. Remaining limitations
- Manual GUI 20-step acceptance remains NOT RUN (user choice). 
- Fresh independent hold-out dataset unavailable.
- Working tree contains many pre-existing untracked temp files from prior sessions (not cleaned).
- The 63 failures were present in the dirty working tree baseline; fixes applied are minimal and targeted.

## 17. Batch 8E verdict
- **PASS (offline baseline restored)** for the collected 1017-test offline suite (3 consecutive clean runs).

## 18. Phase 2 status
- **CONDITIONAL** (unchanged) - offline baseline restored; manual GUI acceptance and fresh independent hold-out still pending.

## 19. Readiness for live regression
- Offline baseline is green. Live regression may proceed only with existing LM Studio config (`huihui-qwen3-4b-instruct-2507-abliterated`, `http://127.0.0.1:1234`, CPU-only, single heavy model) and explicit approval as per AGENTS.

## 20. Git status
- Dirty (pre-existing modified/untracked files + Batch 8E changes). No commit/push.
