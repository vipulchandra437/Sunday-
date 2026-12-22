# Project Inventory

Verified from the working tree at `D:\Project Work\sunday` (branch `main`, HEAD `4d7f8dc` plus
uncommitted Phase 0-2.3 work). Generated dependencies, `.venv`, caches and snapshots are excluded.

## Top level
`.env.example`, `.gitignore`, `AGENTS.md`, `README.md`, `pyproject.toml`, `docs/`, `scripts/`,
`src/sunday/`, `tests/`, `snapshots/` (local, git-ignored recovery copies).

## Source modules (`src/sunday/`)
- `__main__.py` - desktop entry point.
- `brain/` - `context.py` (token budget/context build), `session.py` (single-flight chat
  session, provider factory), `providers/{base,ollama,mock,lmstudio}.py`.
- `core/` - `schemas.py` (strict contracts), `config.py` (loopback/model validation),
  `registry.py` (25 tool specs), `intent.py` (multilingual deterministic parser),
  `planner.py` (structured planner + bounded repair), `semantic_validator.py`
  (requirements, justification, target grounding), `policy.py` (ALLOW/CONFIRM/BLOCK,
  override patterns), `approval.py` (single-use bound approvals), `executor.py`
  (simulated execution), `verification.py` (independent re-read), `task_manager.py`
  (orchestration/state machine), `resources.py` (RAM guard), `errors.py`.
- `tools/` - `base.py` (`SimulationState`, path/URL validation), `mock_{apps,browser,files,notes,system}.py`.
- `services/audit.py` - redacted activity log.
- `ui/` - `app.py`, `approval_dialog.tsx`-equivalent `approval_dialog.py`, `task_card.py`,
  `activity_panel.py`, `theme.py`.

## Scripts
Phase 0/0.1 probes and benchmarks (historical), Phase 1 live smoke, Phase 2/2.1/2.2 evaluators
and performance probes, `verify_phase2_c2_1.ps1`.

## Tests (`tests/`)
`unit/` (agent engine, UI, providers, planner, semantic, policy, task manager, resources,
datasets, corrections), `security/` (Phase 1/2/2.1/2.2), `conftest.py`, `helpers.py`.
Count: 686 automated cases in the last verified run.

## Evaluation datasets (`docs/`)
121-case (`phase2_1_eval_dataset.json`), 56-case (`phase2_2_final_holdout_dataset.json`),
90-case (`phase2_3_independent_dataset.json`), 120-case v2 (`phase2_3_independent_dataset_v2.json`),
C1 focused (20), C2 focused (60), final acceptance v1 (120, `phase2_final_independent_acceptance_v1.json`,
SHA-256 `bae4f70e...`).

## Status classes
- Active: `src/sunday/**`, `tests/**`, evaluator scripts.
- Historical: Phase 0 probe scripts and their JSON evidence, older phase reports.
- Experimental: none currently.
- Unused/duplicated: `computeDashboardReadiness`-style compatibility wrappers do not exist here;
  `lmstudio.py` is optional and inactive by default.
- Misplaced: none found (the repository is single-project).
