# Future Phase Roadmap

Source: `docs/ROADMAP.md`, `docs/CLOUD_ARCHITECTURE.md`, `docs/REMOTE_ACCESS.md`, `AGENTS.md`.
All items below are **NOT STARTED** and are not Phase 2 defects. Phase 3 has NOT been approved.

| Phase | Scope | Current state | Gate before starting |
|---|---|---|---|
| Phase 3 | Real Windows automation adapters (applications, files, notes, system settings/power) | NOT STARTED; `src/sunday/platform_win/__init__.py` is an empty placeholder; all 25 tools simulated | Phase 2 closes; explicit user approval; adapter security tests and deny-list/allowlist proof |
| Phase 4 | Brave browser automation via dedicated automation profile only | NOT STARTED; mock browser only | Phase 3 safety pattern; never personal Brave profile; explicit approval |
| Phase 5 | Full desktop UI (richer task/approval/activity experience) | NOT STARTED; minimal CustomTkinter Chat/Agent Preview UI exists | Explicit approval; manual GUI acceptance of prior phase |
| Phase 6 | Voice input/output | NOT STARTED; `src/sunday/voice/__init__.py` placeholder | Explicit approval; audio privacy/no persistence by default |
| Phase 7 | Cloud AI options and persistent memory | NOT STARTED; `src/sunday/memory/__init__.py` placeholder; cloud OFF by default; Ollama primary | Explicit user approval for any cloud/account/billing; memory privacy design |
| Phase 8 | Background operation and startup/autostart | NOT STARTED; no hidden persistence/autostart | Explicit approval; visible controls/emergency stop |
| Phase 9 | Remote access | NOT STARTED; disabled by default; no tunnels/firewall changes | Explicit approval; Tailscale/auth design per `docs/REMOTE_ACCESS.md`; local-only sensitive approvals |
| Phase 10 | Mobile dashboard | NOT STARTED; no network exposure | Explicit approval; remote security prerequisites |
| Phase 11 | Release/packaging | NOT STARTED | All prior phases accepted; docs/tests/manual evidence complete |

## Boundaries preserved now

- No real Windows, Brave, file, power or shell control exists in current code.
- Ollama (11434) and LM Studio (1234) stay loopback-only; never proxy them through a dashboard.
- Cloud AI is optional and OFF; never silently route to cloud.
- No voice audio persistence, no hidden monitoring/keylogging, no autostart.
- One heavy local model at a time; CPU-only constraints and 15.34 GB RAM require resource discipline.
- Future-phase features are not counted in the Phase 2 issue registry; only option FUT-001 (LM Studio
  model comparison) and FUT-002 (future phases) are recorded as deferred items.

## Prerequisites inherited from Phase 2

Before Phase 3 approval, the project must close or explicitly decide on the Phase 2 unresolved items:
P0 EXEC-002, P1 SEC-002/SEC-004/MOD-001, quality gates, fresh hold-out/regression evidence, 20-step
manual GUI acceptance, and documentation truthfulness.

Status: **NOT STARTED** for every future phase.
