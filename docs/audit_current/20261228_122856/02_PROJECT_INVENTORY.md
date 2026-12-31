# Project Inventory

Verified read-only on 2026-12-28 in `D:\Project Work\sunday` (`VERIFIED` unless marked `REPORTED`).

## Repository and environment

| Item | Value |
|---|---|
| Branch / HEAD | `main` / `113f12fac89daa22e2ef3023ae0cf1558458d666` |
| Origin | `https://github.com/vipulchandra437/Sunday-.git` |
| Package | `sunday` (`pyproject.toml`), source layout `src/sunday/` |
| OS | Windows 11 Home Single Language, build 26300, 64-bit |
| Hardware | AMD Ryzen 5 5625U, 6 cores / 12 threads; integrated AMD Radeon 512 MB reported; 15.34 GB usable RAM |
| Free resources during audit | RAM 7.01-7.25 GB free; C: 64.88 GB free; D: 226.51 GB free |
| Python | 3.12.10 in `.venv` |
| `.env` | Absent |
| Ollama service | Read-only check: `127.0.0.1:11434` unreachable; no Ollama processes; Ollama install/data paths absent |
| LM Studio service | Read-only check: `127.0.0.1:1234` unreachable; `lms ps` reports no model loaded; 5 LM Studio GUI processes were running and were not touched |
| On-disk model | Qwen3 4B GGUF exists at `C:\Users\ranav\.lmstudio\models\...\Huihui-Qwen3-4B-Instruct-2507-abliterated.Q4_K_M.gguf` (2.33 GB); not loaded |
| Working tree | Intentionally dirty: Batch 7C/7D and acceptance documentation uncommitted; preserved; no commit, push, stash, reset or clean performed |

## Code, test and script counts

| Area | Count / detail |
|---|---|
| Production Python files | 42 under `src/sunday/` (including package `__init__.py`; all UTF-8, Devanagari intact, no replacement characters) |
| Test Python files | 64 under `tests/` (62 test modules plus `conftest.py`, `helpers.py`); 583 test functions expanded to 903 collected cases |
| Historical/evaluation scripts | 8 under `scripts/`; `scripts/phase2_2_evaluation.py` is 1,766 lines |
| Registry tools | 25 simulated tools across `mock_apps`, `mock_browser`, `mock_files`, `mock_notes`, `mock_system`; zero real OS/network adapters |
| Largest modules | `task_manager.py` 1172, `intent.py` 1033, `semantic_validator.py` 1017, `ui/app.py` 651, `planner.py` 498, `schemas.py` 489, `ollama.py` 354, `lmstudio.py` 311 |
| Datasets | Frozen 120-case acceptance file `docs/phase2_final_independent_acceptance_v1.json` (40 EN / 40 HI / 40 Hinglish; 60 action, 21 clarification, 21 chat, 9 confirm, 9 reject) |
| Documentation | `docs/` holds architecture, security, decisions, status, test matrix, batch reports, historical evidence JSON and phase reports |

## Audit and evidence directories

- Prior audit V1: `docs/audit/20261222_1520/` - 19 reports, registry and progress checkpoint; fully read as baseline.
- Prior audit V2: `docs/audit_v2/20261222_2158/` - only `00_AUDIT_PROGRESS.md`; never completed and not resumed.
- Current audit output: `docs/audit_current/20261228_122856/` (new; only directory created by this audit).
- Recorded live regression evidence: `%LOCALAPPDATA%\SUNDAY\eval\phase2_final_acceptance_20261228\` (`e2e.json`, `e2e.jsonl`, `e2e.log`, `e2e_resume.log`, `planner.json`, `planner.jsonl`, `planner.log`); treated as REPORTED historical evidence and parsed directly.

## Required documents checked

Present and read: `AGENTS.md`, `README.md`, `docs/ROADMAP.md`, `docs/PHASE_STATUS.md`,
`docs/SECURITY.md`, `docs/TEST_MATRIX.md`, `docs/DECISIONS.md`, `docs/BLUEPRINT.md`,
`docs/PHASE_2_FINAL_ACCEPTANCE_REPORT.md`, `docs/PHASE_2_FINAL_INDEPENDENT_ACCEPTANCE_PLAN.md`,
relevant Phase 2 batch reports, prior V1 audit reports, and current acceptance/checkpoint docs.

**Missing document:** `SUNDAY_Audit_and_Build_Plan.md` is absent from the project root and was not found;
its requirements are therefore UNVERIFIED from that source.

## Changes made by this audit

Only the new directory `docs/audit_current/20261228_122856/` and its audit files. Production source,
tests, frozen datasets, historical evidence, model configuration and services were not modified.
