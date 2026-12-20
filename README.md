# SUNDAY

SUNDAY is a local-first personal AI agent for Windows: it understands English,
Hindi and Hinglish requests (text or voice), plans tasks, controls Windows and
the Brave browser through allowlisted tools, and verifies every action before
reporting success.

> **Status: Phase 0 complete.** This repository currently contains the Phase 0
> audit, architecture and security design, documentation and an empty package
> skeleton. There is no runnable SUNDAY application yet; Phase 1 has not started
> and requires explicit approval. See `docs/PHASE_STATUS.md`.

## At a glance

| Item | Current setup |
|------|---------------|
| Target machine | Acer Aspire Lite AL15-41, AMD Ryzen 5 5625U (6C/12T), integrated Radeon, 15.34 GB RAM, Windows 11 Home Single Language build 26300 |
| Local AI | LM Studio 0.4.31 at `http://127.0.0.1:1234/v1` |
| Local model | `huihui-qwen3-4b-instruct-2507-abliterated` (Qwen3 4B, Q4_K_M, 2.33 GB) |
| Embeddings | `text-embedding-nomic-embed-text-v1.5` (available, not loaded) |
| Browser | Brave at `%LOCALAPPDATA%\BraveSoftware\Brave-Browser\Application\brave.exe` (dedicated automation profile only) |
| Language | Python 3.12.10, project venv planned |
| Dev tool | OpenCode 1.19.6 |

## How SUNDAY works (design)

```
User Request -> Intent Recognition -> AI Planning -> Action Validation
-> Safety Engine -> Tool Execution -> Result Verification -> User Response
```

The model only proposes structured JSON actions. Every action is validated by
Pydantic, checked by an independent permission engine (allow / confirm / block),
executed by an allowlisted tool adapter, and verified before SUNDAY reports
success. The model never executes commands directly.

- Architecture: `docs/ARCHITECTURE.md`
- Security model: `docs/SECURITY.md`
- Decisions and open questions: `docs/DECISIONS.md`
- Blueprint (reconstructed): `docs/BLUEPRINT.md`
- System audit and model test results: `docs/SYSTEM_REPORT.md`
- Test matrix: `docs/TEST_MATRIX.md`
- Phase status: `docs/PHASE_STATUS.md`
- Agent/developer rules: `AGENTS.md`

## Project structure

```
sunday/
├── AGENTS.md              permanent instructions for OpenCode
├── README.md
├── pyproject.toml         project metadata, pytest and ruff config
├── .env.example           environment template (copy to .env)
├── .gitignore
├── docs/                  blueprint, architecture, security, system report, decisions, test matrix, phase status
├── scripts/               Phase 0 probe scripts (stdlib only)
├── src/sunday/            package skeleton: core, brain, tools, platform_win, voice, memory, ui, services, assets
└── tests/                 unit, integration, security, e2e (populated from Phase 1)
```

## Setup (for later phases - not executed yet)

Prerequisites: LM Studio running with the local server on port 1234 and the
model loaded; Python 3.12 (`py -3.12`); Git.

```powershell
# 1. Project-local virtual environment (requires approval before running)
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install SUNDAY in editable mode plus approved dev tools (Phase 1 list)
python -m pip install -e .
python -m pip install pytest ruff

# 3. Environment file
Copy-Item .env.example .env

# 4. Checks
pytest
ruff check .
```

LM Studio check (read-only):

```powershell
Invoke-RestMethod http://127.0.0.1:1234/v1/models
```

Phase 0 validation probes (optional, stdlib only):

```powershell
python scripts/phase0_lm_probe.py
python scripts/phase0_behaviour_probe.py
```

Run the application (Phase 1+; target command, not yet implemented):

```powershell
python -m sunday
```

Dependency installation is done phase by phase with the user's approval; see
`docs/DECISIONS.md` section 6.

## Safety summary

- **Allow automatically:** open approved apps, public browser searches, read
  permitted files, system information, supported volume/brightness changes.
- **Require confirmation:** delete/move files, shutdown/restart, submit forms,
  send messages, install software, modify system settings, send personal data
  online.
- **Block always:** credential extraction, private data disclosure, arbitrary
  shell, elevation, security bypass, unrestricted destructive operations.
- Emergency stop, no hidden persistence or monitoring, separate Brave profile,
  untrusted web/document content, no success without verification.

## Limitations found in Phase 0

- Local model is slow on this laptop under current load (about 4.7 tokens/s
  streaming; 5-13 s for short/structured replies).
- RAM is tight: only ~1.6-1.9 GB free with the model loaded and Brave open.
- LM Studio rejects `json_object` response format; strict `json_schema` works.
- No Hindi Windows TTS voice installed; no built-in "Hey Sunday" wake-word model.
- The original development blueprint was not present; `docs/BLUEPRINT.md` is
  reconstructed from the Phase 0 brief.
