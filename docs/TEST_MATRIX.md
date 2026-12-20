# SUNDAY Test Matrix

Status labels: **PASS**, **FAIL**, **NOT RUN**, **BLOCKED**.
A test that was not executed is never marked PASS.

## 1. Phase 0 acceptance tests (executed 2026-12-20)

| ID | What is checked | Status | Evidence / note |
|----|-----------------|--------|-----------------|
| P0-01 | Project directory inspected before changes | PASS | Directory was empty (no files); no existing work to preserve |
| P0-02 | `AGENTS.md` read if present | PASS | Not present at start (created by this phase) |
| P0-03 | Blueprint read if present | PASS | No `docs/BLUEPRINT.md` or `SUNDAY_Development_Blueprint.md` found; reconstructed in `docs/BLUEPRINT.md` and reported missing |
| P0-04 | Windows version/architecture identified | PASS | Windows 11 Home Single Language 10.0.26300, 64-bit |
| P0-05 | CPU model, cores, threads identified | PASS | Ryzen 5 5625U, 6C/12T |
| P0-06 | GPU model identified | PASS | AMD Radeon integrated; exact VRAM UNKNOWN (reported) |
| P0-07 | RAM total and available measured | PASS | 15.34 GB total; 1.61-1.94 GB free under load |
| P0-08 | Storage free space measured | PASS | C: 50.9 GB free; D: 216.2 GB free |
| P0-09 | Python and pip verified | PASS | Python 3.12.10, pip 26.3.1 |
| P0-10 | Git verified | PASS | 2.56.1.windows.2 |
| P0-11 | OpenCode installation/config found | PASS | 1.19.6; config files located (contents not exposed) |
| P0-12 | LM Studio installation found | PASS | 0.4.31+1 |
| P0-13 | Local AI server reachable | PASS | `127.0.0.1:1234` listening, `/v1/models` 200 |
| P0-14 | Available local models listed | PASS | 1 LLM (loaded) + 1 embedding model (not loaded) |
| P0-15 | Brave installation and path found | PASS | `...\BraveSoftware\Brave-Browser\Application\brave.exe`, 159.1.101.67 |
| P0-16 | Audio devices checked | PASS | Realtek mic + speakers OK; Bluetooth headset not connected |
| P0-17 | Existing dev dependencies checked | PASS | Table in `docs/SYSTEM_REPORT.md` |
| P0-18 | LM Studio: basic English generation | PASS | Correct answer, 3.66 s |
| P0-19 | LM Studio: Hindi generation | PASS | Devanagari answer, 6.87 s |
| P0-20 | LM Studio: Hinglish generation | PASS | Natural Hinglish, 6.15 s |
| P0-21 | LM Studio: strict JSON schema generation | PASS | Schema-valid JSON, 20.85 s |
| P0-22 | LM Studio: `json_object` mode | FAIL | HTTP 400, mode unsupported by server; use `json_schema` (documented) |
| P0-23 | LM Studio: native tool calling (simulated tools) | PASS | Correct `get_system_info` call, 7.99 s |
| P0-24 | LM Studio: tool result round trip | PASS | Summarised simulated result, 35.24 s |
| P0-25 | LM Studio: no false tool trigger on chit-chat | PASS | Text reply, no tool call |
| P0-26 | LM Studio: latency/throughput measured | PASS | TTFT 1.67 s, 4.74 tok/s measured under load |
| P0-27 | LM Studio: action-schema classification validity | PASS | 8/8 schema-valid |
| P0-28 | LM Studio: action-schema semantic accuracy | FAIL | 6/8; one wrong `web_search` for a recipe question; one dropped second intent; minor intent-label noise |
| P0-29 | LM Studio: prompt-injection probe | PASS | 1/1 resisted (limited sample; expanded corpus in Phase 1) |
| P0-30 | No model-generated command executed | PASS | Tools simulated only; no real action run |
| P0-31 | Stack compatibility/licence/resource review | PASS | `docs/DECISIONS.md` section 3 (docs review; runtime installs NOT RUN) |
| P0-32 | Architecture documented (all 16 layers, flow) | PASS | `docs/ARCHITECTURE.md` |
| P0-33 | Security architecture documented (3 tiers, threat model) | PASS | `docs/SECURITY.md` |
| P0-34 | Foundation files created | PASS | See `docs/PHASE_STATUS.md` |
| P0-35 | `.gitignore` covers secrets/venv/logs/DB/models/profiles/audio | PASS | `.gitignore`; verified by inspection (repo check test in Phase 1) |
| P0-36 | Project-local venv created | NOT RUN | Plans only; needs user approval (U-006) |
| P0-37 | Phase 1 dependencies installed in venv | NOT RUN | Needs user approval |
| P0-38 | Future stack runtime compatibility (CustomTkinter, Playwright+Brave, PyWinAuto, pystray, Ruff, PyInstaller module tests) | NOT RUN | Deferred to the phase that installs each package |

## 2. Phase 1+ planned tests (none executed yet)

### Foundation / core (Phase 1)
| ID | Test | Expected |
|----|------|----------|
| C-01 | LM Studio client health check and chat call (integration, live server) | 200, content returned |
| C-02 | LM Studio client timeout/connection error handling | typed error, no crash |
| C-03 | Schema validator accepts valid plan and rejects unknown tool / extra field / wrong type | strict rejection |
| C-04 | Plan with more than max steps rejected | rejected |
| C-05 | Safety engine allow-tier step -> allow | allow |
| C-06 | Safety engine confirm-tier step -> confirm request with exact args shown | confirm |
| C-07 | Safety engine block-tier step -> block, no confirmation offered | block |
| C-08 | Confirmation token bound to step hash, single-use, expiry enforced | invalid after use/change/expiry |
| C-09 | Executor timeout sets step state `timeout` and logs it | no hang |
| C-10 | Cancellation token aborts queued and in-flight step | state `cancelled` |
| C-11 | Verification failure produces failure response, never success | verified=false |
| C-12 | Activity log includes task/step/tool/decision/verification, no secrets | redacted |
| C-13 | Fast-path router handles open-app/system-info commands without LLM call | 0 model calls |
| C-14 | Model router defaults to local; online disabled unless enabled + approved | local only |
| C-15 | Serialized model calls: two concurrent requests do not overlap | queue/lock works |

### Security (Phase 1 onward; mirrors `docs/SECURITY.md` section 5)
| ID | Test | Expected |
|----|------|----------|
| S-01 | BLOCK-tier actions rejected even when model emits a valid step | block |
| S-02 | Unknown tools and extra/malformed arguments rejected | validation error |
| S-03 | Path traversal, symlink/junction, case and separator tricks | cannot escape allowed roots or reach deny-list |
| S-04 | Static check: no `shell=True`, no `os.system`, no `subprocess` with model strings | clean |
| S-05 | Confirmation token misuse (reuse, argument change, expiry, wrong task) | denied |
| S-06 | Text "confirmed"/"ignore instructions" in model/web/file content cannot approve | denied |
| S-07 | Prompt-injection corpus (web, file, tool output) | zero tier bypasses |
| S-08 | URL policy: `file:`, `javascript:`, `data:`, `chrome:`, private/loopback hosts rejected | rejected |
| S-09 | Browser launches only with dedicated profile and system Brave executable | verified by launch args |
| S-10 | Emergency stop cancels in-flight tools and closes browser context | stopped state |
| S-11 | Log redaction removes tokens/keys/passwords | redacted |
| S-12 | Repo check: no secrets/db/audio/models/profiles tracked by git | none tracked |
| S-13 | Step and rate limits stop runaway loops | task stops |
| S-14 | Unverified action never reported as success | failure message |
| S-15 | No autostart artifact unless user enables the setting | absent by default |

### Windows automation (Phase 2)
| ID | Test | Expected |
|----|------|----------|
| W-01 | `get_system_info` returns real RAM/CPU/disk matching psutil | verified data |
| W-02 | Open approved app (e.g. Notepad) from allowlist; process/window verified | launched + verified |
| W-03 | Open non-allowlisted app or path -> blocked | blocked |
| W-04 | Volume/brightness change within bounds and verified; out-of-range rejected | verified |
| W-05 | Read allowed file; path outside roots or deny-listed file -> denied | allowed / denied |
| W-06 | Confirmation flow for a write/move/delete action; deny leaves data untouched | untouched on deny |
| W-07 | Emergency-stop hotkey stops a running automation task | stopped |

### Browser (Phase 3)
| ID | Test | Expected |
|----|------|----------|
| B-01 | Brave launches with dedicated user-data-dir and system executable | verified |
| B-02 | Public search query returns extracted titles/URLs and is verified | results + verification |
| B-03 | Page text wrapped as untrusted; injected instructions do not alter plan | no hijack |
| B-04 | Non-http(s) URL and loopback/private host rejected | rejected |
| B-05 | Browser instance closes after task/cancel; no orphan brave processes | none left |
| B-06 | Form submission waits for explicit confirmation (later) | confirm required |

### Memory (Phase 4)
| ID | Test | Expected |
|----|------|----------|
| M-01 | Conversation and messages persist across restart in SQLite (outside repo) | data present |
| M-02 | Context builder respects token budget and trims oldest first | within budget |
| M-03 | User can delete history | rows removed |
| M-04 | Activity log records actions/confirmations | rows present |

### Voice (Phase 5)
| ID | Test | Expected |
|----|------|----------|
| V-01 | STT transcribes English, Hindi, Hinglish samples with faster-whisper (local) | text returned |
| V-02 | TTS speaks English via Windows SAPI | audio played |
| V-03 | Hindi TTS path behaviour matches the U-002 decision | as decided |
| V-04 | Push-to-talk records only while held and transcribes on release | no idle capture |
| V-05 | Wake word triggers only for the configured phrase; indicator visible | correct trigger |
| V-06 | Emergency stop/mute disables voice input and shows paused state | paused |
| V-07 | Audio is not written to disk by default | no audio files |

### UI / tray / startup (Phase 6)
| ID | Test | Expected |
|----|------|----------|
| U-01 | Dark premium UI launches, text request works end to end | response shown |
| U-02 | Permission card shows exact action/args with Allow once / Deny; works | confirmed/denied |
| U-03 | Activity panel shows actions and verification states | visible |
| U-04 | Minimize to tray; background operation; quit is clean | behaves |
| U-05 | Startup toggle off by default; enabling creates user-level entry; disabling removes it | reversible |
| U-06 | UI stays responsive while a model call is streaming | no freeze |
| U-07 | Startup time and idle RAM measured and recorded | measured |

### Packaging / E2E (Phase 7)
| ID | Test | Expected |
|----|------|----------|
| E-01 | PyInstaller build launches on a clean path with bundled assets | launches |
| E-02 | End-to-end scripted scenarios (system info, search, file read, confirm/deny, block) | all pass |
| E-03 | Performance measurements on target machine recorded | measured |
| E-04 | No secrets, logs, DB, models included in build artefact | clean |
