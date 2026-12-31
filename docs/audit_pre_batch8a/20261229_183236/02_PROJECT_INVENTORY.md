# Project Inventory

## Repository and Git identity (`VERIFIED`)

| Field | Value |
|---|---|
| Root | `D:\Project Work\sunday` |
| Branch | `main` |
| HEAD | `113f12fac89daa22e2ef3023ae0cf1558458d666` ("Preflight simulated file and browser resources (7C)") |
| Origin | `https://github.com/vipulchandra437/Sunday-.git` |
| Remote `main` | `113f12fac89daa22e2ef3023ae0cf1558458d666` (matches local) |
| Working tree | Dirty: 16 modified tracked files; untracked Batch 7C/7D/acceptance docs, audits, tests |

Modified tracked files: `docs/DECISIONS.md`, `docs/PHASE_2_BATCH_4_REPORT.md`,
`docs/PHASE_2_BATCH_7C_PROGRESS.md`, `docs/PHASE_2_EVAL_001_INVESTIGATION.md`,
`docs/PHASE_2_FINAL_INDEPENDENT_PROGRESS.md`, `docs/PHASE_STATUS.md`, `docs/SECURITY.md`,
`docs/TEST_MATRIX.md`, `docs/audit/20261222_1520/16_MANUAL_GUI_ACCEPTANCE_CHECKLIST.md`,
`scripts/phase2_2_evaluation.py`, `src/sunday/core/executor.py`,
`src/sunday/core/schemas.py`, `src/sunday/core/semantic_validator.py`,
`src/sunday/core/task_manager.py`, `src/sunday/tools/mock_files.py`,
`tests/unit/test_semantic.py`.

Untracked files: `docs/PHASE_2_BATCH_7C_REPORT.md`, `docs/PHASE_2_BATCH_7D_PROGRESS.md`,
`docs/PHASE_2_BATCH_7D_REPORT.md`, `docs/PHASE_2_FINAL_ACCEPTANCE_REPORT.md`,
`docs/audit_current/`, `docs/audit_pre_batch8a/`, `tests/security/test_batch8a_browser_dependency.py`,
`tests/unit/test_batch7c_resource_preflight.py`, `tests/unit/test_batch7d_concurrency.py`,
`tests/unit/test_batch7d_operation_families.py`, `tests/unit/test_batch7d_privacy.py`.

Pre-existing working-tree changes beyond snapshot `snapshots/phase2_batch8a_prechange_20261228/`:
`src/sunday/core/semantic_validator.py`, `tests/unit/test_semantic.py`,
`tests/unit/test_batch7c_resource_preflight.py`, and new
`tests/security/test_batch8a_browser_dependency.py`. Prior V3 audit files in
`docs/audit_current/20261228_122856/` also postdate that snapshot. These are preserved; the
current audit only adds files under `docs/audit_pre_batch8a/20261229_183236/`.

## Runtime environment (`VERIFIED`)

- OS: Windows 11 Home Single Language 10.0.26300, 64-bit.
- CPU: AMD Ryzen 5 5625U, 6 cores / 12 threads.
- GPU: AMD Radeon integrated, 512 MB reported.
- RAM: 16,085,040 KB total (~15.34 GB), 8,475,632 KB free (~8.08 GB) during audit.
- Disk: C: 69,538,017,280 bytes free (~64.8 GB); D: 239,955,501,056 bytes free (~223.5 GB).
- Python 3.12.10 in `.venv`; `pip check` clean.
- Ports 11434 (Ollama) and 1234 (LM Studio) **not listening**; LM Studio GUI processes
  running; no `ollama` process observed.
- No live model inference was run.

## Codebase inventory (`VERIFIED`)

- 42 production Python files under `src/sunday/`; 8,601 lines total.
- Layers: `brain/` (providers: ollama, lmstudio, mock; session, context), `core/`
  (config, schemas, registry, intent, planner, semantic_validator, policy, approval,
  resources, executor, verification, task_manager, errors), `services/audit.py`,
  `tools/` (base + mock_apps, mock_browser, mock_files, mock_notes, mock_system), `ui/`
  (app, approval_dialog, activity_panel, task_card, theme).
- Largest modules: `task_manager.py` 1,172; `semantic_validator.py` 1,039; `intent.py` 1,033;
  `ui/app.py` 651; `planner.py` 498; `schemas.py` 489.
- Future packages `platform_win/`, `voice/`, `memory/` contain only `__init__.py` (not
  implemented).
- 25 registered simulated tools: applications (app.open/close/focus), browser
  (open/read/search/summarize), filesystem (create/list/move/read/rename/search/trash),
  notes (create/list/read), system (battery/brightness/lock/memory/restart/shutdown/status/
  volume). All `simulation=True`.

## Tests and documents (`VERIFIED`)

- 65 test Python files under `tests/` (63 JUnit classes); 598 test functions; 938
  parametrized test cases. Security: 8 files / 52 functions; unit: 55 files / 546 functions.
- Docs directory has 93 entries (64 Markdown docs before this audit's additions). Key docs:
  `PHASE_STATUS.md`, `TEST_MATRIX.md`, `DECISIONS.md`, `SECURITY.md`, `ARCHITECTURE.md`,
  `ROADMAP.md`, Batch 7C/7D reports, `PHASE_2_FINAL_ACCEPTANCE_REPORT.md`.
- Referenced but missing docs: `docs/DASHBOARD.md`,
  `docs/SUNDAY_Audit_and_Build_Plan.md`, `docs/SUNDAY_Phase_1_Master_Prompt.md`,
  `docs/notes.md`.
- Frozen dataset: `docs/phase2_final_independent_acceptance_v1.json` (120 cases; 40 EN /
  40 HI / 40 Hinglish per acceptance report); raw SHA-256
  `bae4f70eb6cf1f90bd41232a1976a9b8bf469b7996a064b23dc416ec9bf557e3`, normalized text SHA-256
  `194945a1ea064fe36f28c2fef7b3222e339fb7fc45859b057010b0ebfda150a3`; CRLF working copy.
- Recorded live evidence: `%LOCALAPPDATA%\SUNDAY\eval\phase2_final_acceptance_20261228\`
  (`e2e.json`, `e2e.jsonl`, `planner.json`, `planner.jsonl`, logs) — parsed, not overwritten.
- Snapshot: `snapshots/phase2_batch8a_prechange_20261228/` with `MANIFEST.sha256` (261
  entries), used only for comparison.
- Historical audit V3: `docs/audit_current/20261228_122856/` (20 files) — input-only
  history, not modified. Incomplete V2 audit: `docs/audit_v2/20261222_2158/` (1 file).
