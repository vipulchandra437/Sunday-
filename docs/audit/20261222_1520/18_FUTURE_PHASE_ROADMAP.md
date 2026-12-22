# Future Phase Roadmap

Reconstructed from `docs/ROADMAP.md` (authoritative) and the phase reports. Status: all future
phases are NOT_STARTED and unapproved.

| Phase | Scope | Reusable components today | Missing | Dependencies | Zero-budget? |
|---|---|---|---|---|---|
| 3 | Real Windows automation: read-only system info, approved app launch, volume/brightness, scoped file reads, confirmation-gated file move/delete, verification | Tool registry, policy, approvals, verifier, simulation contracts | Real adapters, OS permission design, per-adapter security review | Batches 1-5 (audit) | Yes |
| 4 | Brave automation (Playwright, dedicated profile): search, open URL, page read, extraction, untrusted wrapping | Browser tool contracts, URL validation | Real Playwright, profile isolation verification | Phase 3 | Yes |
| 5 | Complete desktop UI: settings, plan cards, activity panel, emergency stop, tray | Chat + Agent Preview UI, approval dialog, activity panel | Settings surface, tray, polish | Phases 2-4 | Yes |
| 6 | Voice: push-to-talk, Whisper STT, Windows TTS, wake word | Cancellation, single-flight patterns | Models (download approval), audio pipeline | Phase 5 | Yes (local models) |
| 7 | Optional cloud AI + persistent memory (SQLite) | Provider abstraction, consent patterns | Cloud provider (user decision), memory store | Phases 1/5 | Optional cost |
| 8 | Background operation, startup toggle, resource monitor | ResourceGuard | Tray lifecycle, settings | Phase 5 | Yes |
| 9 | Secure remote access (Tailscale recommended) | Auth layers, policy | Device pairing, revocation, remote approval design | Phases 2/8 | Yes |
| 10 | Mobile dashboard PWA (FastAPI + React) | Backend API patterns | Whole frontend, hosting | Phase 9 | Yes |
| 11 | Integration, optimization, packaging, release | Test suite, docs | PyInstaller, release checklist | All | Yes |

Recommended order: batches 1-5 (Phase 2 closure) -> Phase 3 design + adapter-by-adapter review ->
Phase 4 -> Phase 5 -> 6/7/8 in the user's chosen order -> 9 -> 10 -> 11.

Hardware note: the 16 GB CPU-only laptop is adequate for simulation and text-based local models;
voice + browser + model together will need careful single-workload discipline.
