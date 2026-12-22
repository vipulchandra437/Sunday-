# SUNDAY — Roadmap

Status labels: COMPLETE | NOT_STARTED | IN_PROGRESS | BLOCKED.
Each phase starts only after explicit user approval and ends at its own gate.

| Phase | Scope | Depends on | Exit gate (summary) | Status |
|---|---|---|---|---|
| **P0** | Environment audit, LM Studio validation, initial architecture, security design, docs, skeleton | - | Phase 0 report accepted | COMPLETE (commit `4d7f8dc`) |
| **P0.1** | Ollama-first hybrid architecture upgrade: environment validation, model benchmarks, provider-independent design, resource strategy, security update, remote-access and cloud/dashboard design, docs reconciliation | P0 | Phase 0.1 final report accepted | COMPLETE (pending user review) |
| **P1** | Local model integration and minimal desktop chat: provider interface, OllamaProvider, MockProvider, minimal CustomTkinter chat surface, health/offline handling, error taxonomy, unit/security tests. Phase 1 was approved chat-only: LM Studio adapter, router/fast paths and all tool/planning/safety features deferred | P0.1; approval for `.venv` + packages | Chat works via Ollama with streaming; provider down shows clear state; no tools/side effects yet | CONDITIONAL (2026-12-21; offline/mock + manual GUI PASS; live Ollama smoke NOT_RUN; see `docs/PHASE_1_PROGRESS.md`) |
| **P2** | Structured planning, independent safety engine, mock execution: Pydantic action contracts, strict JSON-schema planner, deterministic fast-path table, validator, SafetyEngine (allow/confirm/block), confirmation binding, mock executor, verifier interface, activity log, cancellation, security tests | P1 | All P2 unit/security tests pass; no real system actions executed | CONDITIONAL (2026-12-21; Phase 2.3: 121-case set all gates PASS, 56-case routing 85.7% / exact 80.0%, independent 90-case routing 73.3% / exact 58.3% below target; simulated only; see `docs/PHASE_2_3_FINAL_REPORT.md`) |
| **P3** | Windows automation: read-only system info, approved app launch, volume/brightness, scoped file reads, confirmation-gated file move/delete (recycle bin), verification per tool, real executor behind safety engine | P2 | W-01..W-07 tests pass; allow/confirm/block enforced end-to-end | NOT_STARTED |
| **P4** | Brave automation: Playwright + system Brave + dedicated profile; public search, open URL, page reading, structured extraction, untrusted-content wrapping, browser verification; form submission only behind confirmation | P2, P3 | B-01..B-06 tests pass; profile isolation verified | NOT_STARTED |
| **P5** | Complete desktop interface (CustomTkinter, dark navy/cyan): chat, plan/permission cards, activity panel, system status, settings, emergency stop, tray (pystray), streaming UI | P2-P4 | U-01..U-07 tests pass; UI responsive during streaming | NOT_STARTED |
| **P6** | Voice and wake-word integration: push-to-talk, faster-whisper local STT, Windows TTS (+ optional Edge-TTS if user opts in), OpenWakeWord "Hey Sunday" (custom model or approved alternative), lazy loading, mute/paused state | P5; approval for Whisper model download | V-01..V-07 tests pass; audio not persisted | NOT_STARTED |
| **P7** | Optional cloud AI and persistent memory: OptionalCloudProvider (consent, redaction, no paid fallback), SQLite conversation memory, context builder, retention controls | P1, P5; user decision on provider/key | Cloud disabled by default; memory persists across restart within budget; redaction tests pass | NOT_STARTED |
| **P8** | Background operation and user-controlled startup: tray-first background, settings toggle for Windows startup (off by default), resource monitor and low-memory warnings, idle unload of voice/browser/models | P5, P6 | Startup toggle reversible; idle memory/CPU targets measured | NOT_STARTED |
| **P9** | Secure remote connectivity: private access (recommended Tailscale), device pairing, per-device auth/revocation, task lifecycle, expiry/idempotency, local-only approvals for sensitive actions, audit | P2, P5, P7, P8 | Remote security tests pass; Ollama/LM Studio unreachable from phone; remote off by default until enabled | NOT_STARTED |
| **P10** | Mobile web dashboard: FastAPI + React/TypeScript PWA, dark navy/cyan theme, all dashboard areas, WebSocket updates, rate limits, CSP | P5, P9 | Dashboard usable on phone over private access; security tests pass | NOT_STARTED |
| **P11** | Integration testing, optimization, packaging, release: E2E suite, performance measurements, PyInstaller build, security review, documentation finalization | P1-P10 | E-01..E-04 pass; release checklist complete | NOT_STARTED |

## Dependency notes
- P1 delivers **no side effects**: it is chat + provider plumbing only. Tools arrive in P2/P3.
- P2 is the security spine; nothing with side effects may be merged before its tests pass.
- P3 and P4 are independent of each other once P2 is done.
- Voice (P6) needs P5's UI for approval prompts and paused state; STT stays local.
- Cloud AI (P7) is optional and never a dependency of P1-P6 or P8 (local mode must work without it).
- Remote access (P9) depends on the safety spine and the desktop settings UI; dashboard (P10) depends on P9.
- Background/startup (P8) precedes P9 so remote serving has a stable app lifecycle.

## Cross-cutting rules (all phases)
- Ollama is the primary local provider; LM Studio is optional; cloud is optional and off by default.
- One heavy local model loaded at a time; 16 GB RAM budget; context budget starts at 4096.
- Safety engine stays independent of every AI provider and every remote client.
- No phase may install dependencies, download models or change system settings without approval.
- Every phase updates `docs/PHASE_STATUS.md`, `docs/TEST_MATRIX.md`, `docs/DECISIONS.md` and the active progress file.
