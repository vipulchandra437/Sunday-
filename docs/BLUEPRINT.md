# SUNDAY Development Blueprint

> **Provenance note:** No original blueprint (`docs/BLUEPRINT.md` or
> `SUNDAY_Development_Blueprint.md`) existed in the project directory when Phase 0
> started (the directory was empty). This document is reconstructed from the
> Phase 0 brief so that later phases have a single requirements reference.
> If an original blueprint exists elsewhere, place it here and diff it against
> this file before Phase 1 starts.

## 1. Vision

SUNDAY is a powerful, intelligent, local-first personal AI agent for Windows that
understands user instructions, plans tasks, controls the computer, operates the
Brave browser and verifies the results of its actions. It is a functional agent,
not a chatbot.

## 2. Confirmed requirements

| Area | Requirement |
|------|-------------|
| Name | SUNDAY |
| OS | Windows (current machine: Windows 11 Home Single Language, build 26300) |
| Hardware target | 16 GB RAM laptop (current: Acer Aspire Lite AL15-41, Ryzen 5 5625U) |
| Budget | Zero mandatory cost |
| Local AI | LM Studio at `http://127.0.0.1:1234/v1`, model `huihui-qwen3-4b-instruct-2507-abliterated` |
| Architecture | Hybrid local + optional online AI (local-first; online off by default) |
| Development environment | OpenCode |
| Primary browser | Brave |
| Languages | English, Hindi, Hinglish |
| Input | Voice and text |
| Voice activation | "Hey Sunday" wake word and push-to-talk |
| Frontend | Modern, premium, futuristic dark theme |
| Capabilities | Windows system automation, browser search and automation, file management, coding assistance |
| Memory | Persistent conversation memory |
| Operation | Background operation, user-controlled automatic startup (off by default) |
| Safety | Balanced, three-tier permission model; independent safety engine |
| Structure | Modular architecture for future capabilities |

### Existing setup to reuse
- LM Studio and OpenCode are already installed and configured.
- Do not install Ollama or download additional large models without approval.
- Do not replace existing AI tooling.

## 3. Phase plan

Phase 0 is the only approved phase so far. Later phases are indicative and each
requires explicit user approval before work starts.

| Phase | Scope (indicative) |
|-------|--------------------|
| 0 | Foundation: environment audit, LM Studio validation, stack review, architecture, security design, docs, project skeleton |
| 1 | Core runtime: LM Studio client, model router with fast-path, structured action schema, Pydantic validator, permission/safety engine, tool registry, executor, verification, activity log, cancellation, CLI harness, unit + security tests |
| 2 | Windows automation adapters: system info, open approved apps, volume/brightness, approved file reads, confirmation flow, emergency stop |
| 3 | Brave browser automation with dedicated profile: search, page reading, verified results |
| 4 | Memory: persistent conversations in SQLite, context management, optional local embeddings |
| 5 | Voice: push-to-talk, STT (faster-whisper), TTS (Windows + optional Edge-TTS), wake word ("Hey Sunday") |
| 6 | Frontend: CustomTkinter dark premium UI, system tray, background operation, user-controlled startup |
| 7 | Packaging and hardening: PyInstaller build, end-to-end tests, security review, performance tuning |

## 4. Architecture layers (required)

1. User interface
2. Voice interface
3. AI model router
4. Intent recognition
5. Task planner
6. Structured action validator
7. Independent permission and safety engine
8. Tool registry
9. Tool executor
10. Windows automation adapters
11. Brave browser automation
12. Memory and context management
13. Result verification
14. Activity logging
15. Error handling
16. Task cancellation

Execution flow:

```
User Request -> Intent Recognition -> AI Planning -> Action Validation
-> Safety Engine -> Tool Execution -> Result Verification -> User Response
```

Hard rule: the AI model never executes arbitrary commands directly. Every system
action passes through the independent permission and execution engine.

## 5. Security requirements

### ALLOW AUTOMATICALLY
- Open approved applications
- Perform public browser searches
- Read permitted files
- Check system information
- Adjust supported volume and brightness settings

### REQUIRE CONFIRMATION
- Delete or move important files
- Shut down or restart Windows
- Submit web forms
- Send emails or messages
- Install software
- Modify consequential system settings
- Send personal information to online services

### BLOCK
- Credential extraction
- Unauthorized private data disclosure
- Arbitrary shell execution
- Unauthorized administrative elevation
- Security protection bypass
- Unrestricted destructive operations

### Additional security requirements
- Run SUNDAY as a standard (non-elevated) Windows user.
- Validate every proposed tool action.
- Use an allowlisted tool registry.
- Treat websites and documents as untrusted information.
- Protect against prompt injection.
- Use a separate Brave automation profile.
- Protect sensitive data and API credentials.
- Require explicit approval for risky actions.
- Provide an emergency stop mechanism.
- Never report success without verified results.
- Never enable hidden persistence or monitoring.

## 6. Performance goals (16 GB RAM laptop)

- Local-first inference; avoid unnecessary background processes.
- Model context length, speech model memory, browser memory, UI responsiveness,
  startup time and concurrent AI workloads must be budgeted against measured
  hardware limits (see `docs/SYSTEM_REPORT.md` and `docs/DECISIONS.md`).
- No invented benchmarks: every performance number must be measured.

## 7. Target project structure

```
SUNDAY/
├── AGENTS.md
├── README.md
├── pyproject.toml
├── .env.example
├── .gitignore
├── docs/            BLUEPRINT, ARCHITECTURE, SECURITY, SYSTEM_REPORT, DECISIONS, TEST_MATRIX, PHASE_STATUS
├── src/sunday/      core, brain, tools, platform_win, voice, memory, ui, services, assets
├── tests/           unit, integration, security, e2e
└── scripts/
```

## 8. Development rules

- Work systematically; one approved phase at a time.
- Do not fabricate results; mark unperformed checks `NOT RUN`.
- Do not overwrite existing useful work.
- Do not install dependencies, download models or change system settings without approval.
- Do not implement fake functionality or advance beyond the requested phase.
- Document engineering decisions.

---

## 9. Phase 0.1 Amendment — Ollama-First Hybrid AI Architecture (approved direction)

This section amends the provider and roadmap parts of the blueprint. Sections 1-8 remain the
original Phase 0 record. Where they conflict, this amendment wins.

### 9.1 Inference providers
- **Ollama (primary local)**: installed 0.40.25 at `127.0.0.1:11434`, installed model `llama3.2:latest` (3.2B Q4_K_M, CPU-only on this laptop). Local models only; reject `-cloud`/cloud-backed models.
- **LM Studio (optional local alternative)**: installed 0.4.31 at `127.0.0.1:1234`, model `huihui-qwen3-4b-instruct-2507-abliterated`; optional higher-discipline fallback; one heavy model loaded at a time.
- **Optional cloud AI**: off by default; Gemini/Groq candidates via OpenAI-compatible HTTPS; pricing/quotas UNKNOWN; consent + redaction + no paid fallback.
- OpenCode's own model/provider configuration is out of scope and must not be modified.

### 9.2 Four logical components (one simple application)
SUNDAY Desktop (UI, voice, approvals, e-stop) · SUNDAY Brain (providers, router, intent, planning, context) · SUNDAY Agent (registry, safety engine, Windows/Brave automation, files, executor, verifier, audit) · SUNDAY Cloud (optional cloud inference, future secure remote connectivity, dashboard).

### 9.3 Operating modes
`LOCAL_ONLY` (default) · `CLOUD_ONLY` · `HYBRID` · `REMOTE` (future authenticated access channel, disabled by default).

### 9.4 Deterministic fast path
Bounded commands (open calculator, check battery, open brave, check RAM, set volume to N) are
recognized without an LLM call and produce the same validated action schema; they pass the
same safety engine. Ambiguous/multi-intent commands use the planner.

### 9.5 Security (unchanged core, extended)
Execution boundary: request -> intent (fast path or planner) -> strict schema validation ->
independent safety engine -> trusted approval when required -> allowlisted executor ->
verification -> redacted audit -> response. All models, websites, documents, tool outputs and
remote messages are untrusted. BLOCK categories cannot be overridden by approval.
Details: `docs/SECURITY.md`.

### 9.6 Remote access and dashboard (design only)
- Remote: private networking (Tailscale recommended) + device pairing/keys + revocable per-device auth; task lifecycle with expiry, idempotency, no auto-retry of uncertain mutations; sensitive remote approvals require the local desktop; nothing implemented; disabled by default. See `docs/REMOTE_ACCESS.md`.
- Dashboard: future FastAPI + React/TypeScript responsive PWA, dark navy/cyan theme, ten areas (chat, device status, system info, Brave tasks, approved file ops, task history, pending approvals, activity logs, emergency stop, settings). See `docs/CLOUD_ARCHITECTURE.md`.

### 9.7 Roadmap
P0 (done) -> P0.1 (this phase) -> P1 local provider integration + minimal chat -> P2 planning/safety/mock execution -> P3 Windows automation -> P4 Brave automation -> P5 desktop UI -> P6 voice/wake word -> P7 optional cloud AI + memory -> P8 background/startup -> P9 secure remote connectivity -> P10 mobile dashboard -> P11 integration/packaging/release. See `docs/ROADMAP.md` for dependencies and exit gates.

### 9.8 Resource rules for 16 GB RAM
Context budget 4096 tokens (prompt length separate from runtime KV allocation); one local model
generation at a time; bounded outputs and planner steps; streaming; short system prompts; lazy
voice/browser; no simultaneous Ollama + LM Studio models; measurable targets are design goals,
not results. See `docs/ARCHITECTURE.md` §12 and `docs/MODEL_BENCHMARK.md`.
