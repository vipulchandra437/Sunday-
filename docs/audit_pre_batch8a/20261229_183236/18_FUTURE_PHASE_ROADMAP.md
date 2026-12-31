# Future Phase Roadmap

Source: `docs/ROADMAP.md`, `docs/ARCHITECTURE.md`, `AGENTS.md`. No future phase is started or
approved in this audit. All remain **NOT STARTED / NOT APPROVED** until explicit user
approval after Phase 2 closure.

| Phase | Scope | Status | Notes / prerequisites |
|---|---|---|---|
| Phase 3 | Real Windows automation (apps, filesystem, notes, system power/settings) via allowlisted real adapters | **NOT STARTED / NOT APPROVED** | Requires Phase 2 closure + explicit approval; keep permission engine, approvals, verifier, deny-list paths/junction checks, redaction |
| Phase 4 | Brave browser automation using dedicated automation profile only | **NOT STARTED** | Never touch personal Brave profile; Phase 3 prerequisites |
| Phase 5 | Full desktop UI (broader task/activity UX, accessibility, prefix/global UX decisions) | **NOT STARTED** | Manual 20-step GUI acceptance still pending for current UI |
| Phase 6 | Voice/wake-word (opt-in, not persisted by default) | **NOT STARTED** | Model download/install requires approval |
| Phase 7 | Cloud AI (optional, OFF by default) + persistent memory (sqlite) | **NOT STARTED** | No cloud account/billing/data sharing without approval; never route silently; keep local-only default |
| Phase 8 | Background/startup (opt-in; no hidden persistence) | **NOT STARTED** | Autostart/settings changes require approval |
| Phase 9 | Remote access (e.g., Tailscale private network, authenticated, disabled by default) | **NOT STARTED** | Established auth/crypto only; sensitive actions local-only; cloud never approves own actions |
| Phase 10 | Mobile dashboard / companion | **NOT STARTED** | Depends on remote security design |
| Phase 11 | Release/packaging/signing | **NOT STARTED** | Depends on all prior gates |

## Deferred items currently recorded in registry

- **FUT-001 (P3, DEFERRED):** LM Studio model comparison not run; optional future; services
  were offline in this audit; requires approval and one heavy model at a time.
- **FUT-002 (P3, DEFERRED):** Real adapters, Brave, voice, cloud, remote, mobile, memory;
  deferred to Phases 3+; current packages `platform_win`, `voice`, `memory` are empty
  placeholders; all 25 tools are simulations.

## Guardrails for any future phase

- No generic shell/PowerShell/cmd/registry/Run-dialog tool; no `shell=True`; no arbitrary
  generated scripts or elevation helpers.
- Safety tier from ToolSpec metadata, never model output; BLOCK cannot be approved.
- Confirmations bound to exact task/action/args hash, short-lived, single-use, invalidated on
  change; trusted local code enforces them.
- Untrusted page/file/tool/model content wrapped in `<untrusted>`; never treated as
  instructions. Never report success without verification; uncertain = UNKNOWN_OUTCOME.
- Runtime data under `%LOCALAPPDATA%\SUNDAY\`; logs redacted; no secrets in git.
- Preserve historical evidence files and never overwrite measurements.
