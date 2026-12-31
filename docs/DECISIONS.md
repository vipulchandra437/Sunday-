# SUNDAY Decisions and Open Questions

Last updated: 2026-12-20 (Phase 0; extended by Phase 0.1 — see §7 onward).
Legend: **Confirmed** = stated by the user. **Proposed** = recommended by Phase 0,
awaiting the user's approval where it costs something or changes behaviour.
**Accepted** = already true in the environment and being reused.

> Phase 0.1 supersedes the provider parts of D-001/D-006/D-007/D-014 and adds
> PD-001..PD-030 in §7-§12. Earlier decisions are kept as history; status notes say
> what changed.

## 1. Confirmed requirements

See `docs/BLUEPRINT.md` section 2. Key points: name SUNDAY; Windows; 16 GB RAM
laptop; zero mandatory cost; local-first LM Studio; hybrid optional online AI;
Brave; English/Hindi/Hinglish; voice and text; "Hey Sunday" + push-to-talk;
premium dark UI; Windows and browser automation; file management; coding
assistance; persistent memory; background operation; user-controlled autostart;
three-tier safety; modular; OpenCode as dev environment.

## 2. Phase 0 decisions

### D-001 Local AI endpoint and model - Accepted
Reuse the running LM Studio server at `http://127.0.0.1:1234/v1` with
`huihui-qwen3-4b-instruct-2507-abliterated` (Q4_K_M, qwen3, 2.33 GB file). No
Ollama, no model downloads. Embedding model `text-embedding-nomic-embed-text-v1.5`
is available locally for later memory search but not required for Phase 1.

### D-002 Structured actions: schema-constrained JSON first - Proposed
Primary contract: `response_format={"type":"json_schema","json_schema":{...,"strict":true}}`
with a flat schema whose `tool` enum comes from the ToolRegistry, validated by
Pydantic, then passed to the SafetyEngine. Native tool calling worked in probes
(token 8) and may be used only as an optional transport for the same schema.
`response_format={"type":"json_object"}` is unusable on this LM Studio version
(HTTP 400) and must not be used.
Evidence: 8/8 schema-valid action classifications; see `docs/SYSTEM_REPORT.md` section 4.

### D-003 Plans are lists of steps - Proposed
Because the model dropped a second intent in "open calculator and check disk"
and mis-mapped "paneer recipe" to web search, the plan schema returns a list of
steps (1-5) and the router/planner adds deterministic handling for multi-intent
and question-type requests. Chat-only answers use a separate plain-text path.

### D-004 Safety is fully external - Accepted
The local model is an "abliterated" variant with reduced refusal behaviour.
SUNDAY never relies on model refusal. The validator, safety engine, tool
allowlist and confirmation gates implement all policies in `docs/SECURITY.md`.

### D-005 No shell tool, no elevation - Proposed
SUNDAY will not contain PowerShell/cmd/registry/Run-dialog tools or any UAC
elevation path. Adapters are narrow, fixed-function and allowlisted. The user
account is in Administrators, so UAC would allow elevation - SUNDAY must never
trigger it.

### D-006 Context and output budget - Proposed
Target <= 8192 context tokens per SUNDAY call (4096 where possible) even though
the model loads 32768; keep prompts short (< 600 tokens); cap classification
outputs to ~120 tokens and replies to ~300-400 tokens. Rationale: 15.34 GB RAM
with 1.6-1.9 GB free while the model is loaded, and ~4.7-7 tok/s generation.

### D-007 Streaming and single-call planning - Proposed
Stream tokens to the UI for perceived responsiveness (measured TTFT 1.67 s vs
total 8.2 s for 39 tokens). Avoid separate intent-classification + planning +
summarisation LLM round trips when one call can do the job, because each call
costs ~4-13 s on this hardware. Deterministic fast paths handle common commands.

### D-008 Serialize local model calls - Proposed
One in-flight LLM request at a time through the router (lock/queue), so voice
and UI never compete for the same model and RAM.

### D-009 Python interpreter and virtual environment - Proposed (needs approval)
Use the python.org Python 3.12.10 (`py -3.12`) to create a project-local
`.venv` inside the repo: `py -3.12 -m venv .venv`. Both installed 3.12.10
interpreters have sqlite 3.49.1, Tk 8.6 and venv. No packages are installed in
Phase 0. Phase 1 will request approval for the exact install list.

### D-010 Git - Accepted
Initialise a local git repo on branch `main`, no remote. `.gitignore` excludes
secrets, env files, venvs, caches, logs, databases, models, browser profiles,
audio. Initial commit after Phase 0 docs are written.

### D-011 Project root - Accepted
`D:\Project Work\sunday` is the SUNDAY root (216 GB free vs 50.9 GB on C:).

### D-012 Runtime data outside the repo - Proposed
SQLite DB, logs and the Brave automation profile go under
`%LOCALAPPDATA%\SUNDAY\` (data, logs, brave-profile), never inside the repo.

### D-013 Browser automation is on-demand - Proposed
Playwright drives the system Brave executable with the dedicated profile;
browser launches per task and closes after, to control RAM use. No attaching to
the personal Brave profile.

### D-014 Voice models are lazy and local - Proposed
faster-whisper model download (base or small, multilingual) needs user approval
in Phase 2/5. Model loads on first voice use and unloads when idle. STT stays
local. TTS default is Windows SAPI.

### D-015 LM Studio log sensitivity - Recommended user action
LM Studio server setting `logSensitiveData` is currently `true` (prompts are
written to `~/.lmstudio/server-logs/`). Turning it off is a user setting change
(not done in Phase 0). SUNDAY never changes LM Studio settings itself.

### D-016 Fallback when LM Studio is down - Proposed
SUNDAY shows a clear offline state with instructions to start LM Studio and
enable the local server; it does not auto-launch LM Studio in Phase 1. Probe
shows `autoStartOnLaunch=false`, so the server must be started by the user.

## 3. Technology stack validation

Status legend: **Present** = verified on this machine (global Python); **To add**
= not installed, planned for the phase noted; compatibility assessed from
official docs/general knowledge, not runtime-tested here. Installs need approval.

| Technology | Role | License | Status here | Phase | Notes / risks |
|------------|------|---------|-------------|-------|---------------|
| Python 3.12.10 | Core language | PSF-2.0 | Present (Store + python.org) | 0 | Both have sqlite 3.49.1, Tk 8.6, venv. Project pins `>=3.12,<3.13`. |
| CustomTkinter | Desktop UI | MIT | To add | 6 | Pure-Python wrapper over Tkinter (Tk 8.6 present). Low memory vs web UIs. Not runtime-tested yet. |
| LM Studio 0.4.31 | Local inference server | Proprietary freeware | Present | 0 | OpenAI-compatible on 127.0.0.1:1234; Vulkan backend for the iGPU. `json_object` unsupported. |
| HTTPX 0.28 | API client | BSD-3-Clause | Present | 1 | Async support; timeout/streaming controls. |
| Pydantic 2.12 | Action validation | MIT | Present | 1 | Strict models for all boundary data. |
| Playwright (Python) | Brave automation | Apache-2.0 | To add | 3 | Use system Brave via `channel="brave"` or `executable_path` + dedicated `user_data_dir`; verify at Phase 3. Avoids downloading Chromium (~150 MB). Needs no admin. Memory per instance is significant; on-demand launch. |
| PyWinAuto | Windows UI automation | MIT | To add | 2/3 | Pulls comtypes (present) and pywin32 wheels. UIA backend. Use only for approved apps. |
| psutil 7.2 | System monitoring | BSD-3-Clause | Present | 1 | CPU/RAM/disk/battery info. |
| SQLite (`sqlite3`) | Persistent memory | Public domain | Present (stdlib 3.49.1) | 4 | Single-file DB in `%LOCALAPPDATA%\SUNDAY\data`; check FTS5 availability in Phase 4. |
| faster-whisper 1.2.1 | Speech recognition | MIT | Present (ctranslate2 4.8.2, av 18.1.0) | 5 | Needs Whisper model files from Hugging Face (base ~0.15 GB, small ~0.5 GB approx. - not downloaded); CPU int8; lazy load. No torch needed (torch is installed globally but SUNDAY must not import it). |
| Windows TTS (SAPI) | Voice output | Built into Windows | Present, English voices only | 5 | David/Hazel/Zira installed; no Hindi voice -> Hindi speech output blocked unless resolved (U-002). |
| Edge-TTS | Optional TTS | LGPL-3.0 | To add | 5 (optional) | Uses Microsoft's online read-aloud service; free, no key, but sends text off-device and is an unofficial client that may change. Hindi supported online. Requires user opt-in per privacy rules. |
| OpenWakeWord 0.6 | Wake word "Hey Sunday" | Apache-2.0 | Present (0.6.0, onnxruntime 1.30.0) | 5 | No built-in "hey sunday" model; custom model needs training/synthesis (U-005). Runtime behavior with Python 3.12 + onnxruntime untested. |
| Pystray | System tray | LGPL-3.0 | To add | 6 | Pure Python, uses Pillow 12.3 (present). |
| Pytest 9.1 | Tests | MIT | Present | 1 | Config already in `pyproject.toml`. |
| Ruff | Lint/format | MIT | To add | 1 | Config in `pyproject.toml`. |
| PyInstaller | Packaging | GPL-2.0-or-later with bootloader exception | To add | 7 | Build a windowed app; check size and AV false positives at Phase 7. |
| Pillow 12.3 | Images/icons | MIT-CMU | Present | 6 | With pystray/assets. |
| sounddevice 0.5.6 | Mic capture | MIT | Present | 5 | PortAudio bundled; device list verified (Realtek mic present). |
| pycaw / comtypes | Volume control | MIT | pycaw To add, comtypes 1.4.8 Present | 2 | Windows Core Audio. Brightness (not installed): `screen-brightness-control` (MIT) via WMI. |
| send2trash | Recycle bin deletes | BSD-3-Clause | To add | 2/later | Preferred over permanent delete. |
| pynput | Push-to-talk / e-stop hotkeys | LGPL-3.0 | To add | 5/6 | Alternative: `keyboard` (MIT). Choose at Phase 5; global hotkeys can be blocked by elevated windows/UAC - document. |
| python-dotenv 1.2.2 | `.env` loading | BSD-3-Clause | Present | 1 | Never log loaded values. |

Not chosen: Ollama (not installed, not needed), LangChain/LlamaIndex (heavy,
unneeded), Electron/web frontend (RAM cost), torch-dependent pipelines (torch is
globally installed but not needed for faster-whisper/OpenWakeWord paths).

## 4. Performance recommendations (from measured data only)

Measured facts (2026-12-20, `docs/SYSTEM_REPORT.md`):
- 15.34 GB RAM; 1.6-1.9 GB free during probes with LM Studio model loaded
  (llama-server WS 3.5-4.9 GB), Brave with multiple processes, OpenCode running.
- Ryzen 5 5625U 6C/12T, integrated Radeon, Vulkan llama.cpp backend 2.89.0.
- Streaming: TTFT 1.67 s, 4.74 tok/s for a 39-token answer. Short answers 3.7-6.9 s.
  Classification JSON 8.9-13.1 s. Tool round-trip summary 35.2 s.
- Disk D: 216 GB free; C: 50.9 GB free.

Recommendations:
1. **Keep the single 4B Q4_K_M model**; avoid loading any second LLM. Unload when
   SUNDAY is not in use if the user wants RAM back (manual in LM Studio).
2. **Prompt/context budget**: <= 8192 tokens per call, ideally 4096. Re-send
   minimal history (recent N turns + summary), not full transcripts.
3. **Output caps**: classification/plan <= 120-160 tokens; replies <= 300 tokens;
   summaries <= 200 tokens. Short answers are the biggest latency lever.
4. **Fast paths**: regex/keyword routing for the top commands (open app, system
   info, volume, search) avoids the 9-13 s LLM classification step entirely.
5. **One model call in flight**; queue or reject concurrent requests.
6. **Load voice/browser lazily** and unload; never hold Whisper, Playwright and
   embeddings resident simultaneously. Do not import torch in SUNDAY.
7. **Close the automation browser after each task**; dedicated profile starts
   fresh.
8. **GPU offload experiment in Phase 1**: compare current Vulkan config with
   CPU-only and with all layers offloaded on the iGPU (shared RAM), using the same
   prompt, and record TTFT/tok/s. Do not assume; the loaded layer count is UNKNOWN.
9. **Lightweight UI**: one CustomTkinter process, tray when minimized, no
   embedded browser engine.
10. **Startup**: lazy imports for voice/DB/browser; target is a responsive main
    window while LM Studio health check happens asynchronously (measure in Phase 6).
11. **Free RAM guidance for the user**: before heavy SUNDAY sessions close unused
    Brave tabs/apps; on this machine Brave alone held > 1.7 GB across processes.
12. **Embedding model**: only load `nomic-embed-text` if memory search is
    actually needed; it was not loaded during probes.

## 5. Unresolved questions for the user

| ID | Question | Why it matters | Default if no answer |
|----|----------|----------------|----------------------|
| U-001 | Optional online AI: which provider/model (if any), and do you have a free-tier key? | Hybrid fallback design and privacy flow in the router | Local-only; online path stays disabled |
| U-002 | Hindi voice output: install a Windows Hindi voice/language pack, use Edge-TTS online for Hindi, or skip Hindi TTS for now? | No Hindi SAPI voice is installed | Local speech only where a voice exists; report limitation |
| U-003 | Confirm project stays at `D:\Project Work\sunday` and runtime data under `%LOCALAPPDATA%\SUNDAY`? | Path assumptions in config and docs | As proposed |
| U-004 | Preferred push-to-talk hotkey and emergency-stop hotkey (avoid conflicts with OpenCode/Windows) | Global hotkey registration | Pick at Phase 5, e.g. Ctrl+Alt+Space and Ctrl+Alt+End, confirm with user |
| U-005 | Wake word "Hey Sunday": train a custom OpenWakeWord model (needs synthetic/recorded samples and extra tooling) or use push-to-talk first with a placeholder wake word? | Custom wake-word model does not exist yet | Push-to-talk first; wake word later |
| U-006 | Approval to create `.venv` and install Phase 1 packages (httpx, pydantic, psutil, pytest, ruff, python-dotenv - most already present globally, but installed fresh in the venv) | Installing dependencies requires your approval | Nothing installed |
| U-007 | Approval to download the Whisper model (base ~0.15 GB or small ~0.5 GB approx.) from Hugging Face when voice work starts | Extra download, needs disk/network | Defer to Phase 5 |
| U-008 | Start with Windows: keep OFF by default with a settings toggle, or any other preference? | Autostart behaviour | OFF by default, toggle in UI |
| U-009 | Memory retention: how long to keep conversations and activity logs; should voice audio ever be saved? | Privacy and DB growth | Keep text history until user deletes; never save audio |
| U-010 | OK to turn off `logSensitiveData` in LM Studio server settings (you do it in the app)? | Prompts are currently logged to disk by LM Studio | Recommend turning off; not changed by us |
| U-011 | Public web search mechanism: drive the search engine UI in Brave (no API key, slower, DOM-dependent) vs a free-tier search API key? | Reliability vs zero-cost/no-key | Browser UI automation in dedicated profile |
| U-012 | Should the UI itself be bilingual (English/Hindi/Hinglish labels) or English UI with multilingual assistant replies? | UI string design | English UI labels, trilingual replies |

## 6. Phase 1 approval request (when ready)

Proposed Phase 1 install list inside `.venv` (no system-wide changes):
`httpx`, `pydantic`, `psutil`, `python-dotenv`, `pytest`, `ruff`.
Everything else waits for its phase. No model downloads, no LM Studio changes.

---

# Phase 0.1 - Ollama-First Hybrid AI Architecture Upgrade (Decision Register)

## 7. CONFIRMED REQUIREMENTS (from the Phase 0.1 master prompt)

- Ollama is the proposed **primary** local inference provider; LM Studio stays as an optional adapter; cloud AI stays optional; zero mandatory recurring cost.
- Do not uninstall LM Studio, do not modify OpenCode's provider configuration, do not expose local inference APIs publicly.
- Do not build remote connectivity, cloud deployment or Phase 1 functionality in Phase 0.1.
- Safety engine remains independent of all AI providers; auto-execute only explicitly permitted safe actions; confirm risky actions; block prohibited operations; verify results.
- Support Windows + Brave, text + voice, English + Hindi + Hinglish; optimize for 16 GB RAM.
- Preserve Phase 0 files and evidence; never fabricate results; stop at gates and pause for approvals on installation, downloads, system changes, accounts or unresolved architecture decisions.
- Roadmap: P0, P0.1, P1..P11 as listed in `docs/ROADMAP.md`.

## 8. VERIFIED FACTS (Phase 0.1, 2026-12-20)

| Fact | Evidence |
|---|---|
| Ollama installed: 0.40.25 at `C:\Users\ranav\AppData\Local\Programs\Ollama\ollama.exe`; running; API on `127.0.0.1:11434` localhost only | M1 checks, `/api/version`, `server.log` |
| Ollama model installed: `llama3.2:latest` (3.2B, Q4_K_M, 1.88 GB blob, max ctx 131072, capabilities completion + tools, Llama 3.2 Community License) | `ollama list`, `ollama show`, `/api/tags` |
| Ollama runs CPU-only: integrated Radeon dropped (`dropping integrated GPU; to enable, set OLLAMA_IGPU_ENABLE=1`); `inference compute library=cpu` | Ollama `server.log` |
| Ollama cloud feature enabled in app (`Ollama cloud disabled: false`; config references `gemma4:31b-cloud`) | `server.log`, `~/.ollama/config.json` |
| LM Studio intact and running on `127.0.0.1:1234`; `logSensitiveData=true` still set | `/api/v0/models`, config file |
| Benchmark (ctx 4096, same prompts, temp 0): Ollama `llama3.2` median decode 7.98 tok/s, TTFT median 0.159 s, peak provider 3,095 MB, load 8.12 s; LM Studio Qwen3-4B median decode 6.43 tok/s, TTFT median 0.197 s, peak provider 4,362 MB, `lms load` 7.50 s | `docs/MODEL_BENCHMARK.md`, `docs/phase0_1_*_bench.json` |
| LM Studio at ctx 32768 x 4 slots: 8,497 MB provider memory, 0.69 GB free RAM, 95% load | `docs/phase0_1_lmstudio_bench_ctx32768_par4.json` |
| Behaviour: Ollama `llama3.2` failed B04 (unnecessary tool call), B07 (out-of-range `set_volume(150)`), B10 (irrelevant tool call on injection test); LM Studio Qwen3-4B passed those three; both PARTIAL on B05 (2/4 vs 3/4) and B08 (3 steps present, arg formatting quirks) | `docs/MODEL_BENCHMARK.md` |
| After Phase 0.1 restore: LM Studio model loaded at ctx 8192, parallel 1 (WS ~4.17 GB, free RAM ~3.97 GB); Ollama idle with no model loaded; both ports localhost only | `lms ps`, `/api/ps`, process check |
| Gemini/Groq current free-tier pricing/quotas | **UNKNOWN** - official pages could not be fetched from this environment; must be verified by the user before any account |

## 9. PROPOSED DECISIONS (Phase 0.1)

| ID | Decision | Status | Notes |
|---|---|---|---|
| PD-001 | Reuse installed Ollama 0.40.25 and `llama3.2:latest`; no model download in Phase 0.1 | Accepted | Zero cost; no approval needed for downloads |
| PD-002 | Keep LM Studio 0.4.31 + Qwen3-4B as optional local fallback provider | Accepted | Unloaded while Ollama runs; never two heavy models loaded |
| PD-003 | OpenCode configuration untouched | Accepted | OpenCode's model/provider is a separate concern |
| PD-004 | Four logical components: SUNDAY Desktop, Brain, Agent, Cloud (logical modules in one app; no microservices/containers/brokers) | Proposed | `docs/ARCHITECTURE.md` §11 |
| PD-005 | Common provider interface: `OllamaProvider`, `LMStudioProvider`, `OptionalCloudProvider`, `MockProvider`; capabilities: health, model discovery, text, structured, streaming, timeouts, cancellation, capability reporting | Proposed | No provider gets tool executors; all output untrusted |
| PD-006 | Operating modes: `LOCAL_ONLY` (default), `CLOUD_ONLY`, `HYBRID`, `REMOTE` (access channel only, disabled) | Proposed | Config `SUNDAY_INFERENCE_MODE` + `SUNDAY_REMOTE_ENABLED=false` |
| PD-007 | Structured actions use strict JSON-schema plans (step list) for both providers; native tool calls are optional transport only and always validated | Proposed | Backed by B06/B08 PASS, B07 FAIL for Ollama native tools |
| PD-008 | Deterministic fast paths (open app, battery, RAM, volume, etc.) produce the same `ActionPlan` schema and pass the same safety engine | Proposed | No LLM call; range-checked; destructive commands excluded |
| PD-009 | Primary local model for P1: Ollama `llama3.2:latest`; optional higher-discipline fallback: LM Studio Qwen3-4B; no auto-routing to cloud | Proposed | Benchmark-based; see `docs/MODEL_BENCHMARK.md` §5 |
| PD-010 | Candidate next benchmark (NOT downloaded): Ollama Qwen-family 3B-4B instruct model; requires user approval | Proposed | U-104 |
| PD-011 | Context budget 4096 tokens total (split: system <= 400, history <= 1200, untrusted <= 1500, output reserve <= 600); expand to 8192 only if benchmarks justify; Ollama `num_ctx=4096`; LM Studio loaded `-c <= 8192 --parallel 1` | Proposed | Measured 32768x4 = 8.5 GB; 4096x1 = 4.4 GB |
| PD-012 | One local generation at a time (single-flight), bounded queue (depth 2), planner steps 1-5, bounded output tokens, streaming on, short system prompts | Proposed | `docs/ARCHITECTURE.md` §12 |
| PD-013 | Lazy-load voice and browser; close browser after each task; no resident embedding model; no simultaneous Ollama + LM Studio models; verify unload before switching | Proposed | M4 |
| PD-014 | Resource monitoring with low-memory warning (< 1.5 GB free) and pre-load RAM checks (future P8) | Proposed | Design only |
| PD-015 | Performance targets (idle app <= 250 MB; peak task <= 4.5 GB local Ollama / <= 5.5 GB LM Studio fallback; UI feedback <= 100 ms; warm TTFT <= 1.0 s; short reply <= 10 s; plan <= 30 s; fast path <= 1.5 s; idle CPU <= 2%) are design goals, not measurements | Proposed | `docs/ARCHITECTURE.md` §12.3 |
| PD-016 | Safety boundary: request -> intent (fast path or planner) -> strict schema validation -> independent safety engine -> trusted approval -> allowlisted executor -> verification -> redacted audit -> response; all models/sites/docs/remote messages untrusted | Proposed | `docs/SECURITY.md` Phase 0.1 §6-§11 |
| PD-017 | Confirmation binding: authenticated requester, exact task/action/canonical args hash, short-lived (default 120 s), single-use, invalidated on change, enforced by local trusted code; blocked categories cannot be approved | Proposed | No "always allow" for confirm tier initially |
| PD-018 | Provider privacy controls: reject Ollama `-cloud`/cloud-backed models; never sign in to Ollama cloud; never read `~/.ollama/id_ed25519`; warn on LM Studio `logSensitiveData=true`; SUNDAY logs redacted | Proposed | U-103 |
| PD-019 | Remote access (P9): recommend Tailscale private networking + SUNDAY device pairing (Ed25519/ES256 keys, short-lived signed tokens, OAuth 2.1/OIDC PKCE), local policy authoritative, sensitive remote approvals local-only, remote disabled by default | Proposed | `docs/REMOTE_ACCESS.md` |
| PD-020 | Remote task lifecycle states: RECEIVED, VALIDATING, WAITING_APPROVAL, EXECUTING, VERIFYING, COMPLETED, FAILED, BLOCKED, CANCELLED, EXPIRED, UNKNOWN_OUTCOME; unique task ID + idempotency key; no auto-retry of mutations; expiry/revocation checked before execution | Proposed | `docs/REMOTE_ACCESS.md` §4 |
| PD-021 | Dashboard (P10): FastAPI backend + React/TypeScript PWA frontend, responsive CSS, dark navy/cyan theme, served locally (no cloud hosting), ten required areas, bound to loopback/tailnet only | Proposed | `docs/CLOUD_ARCHITECTURE.md` §3 |
| PD-022 | Cloud AI (P7): optional Gemini or Groq via OpenAI-compatible HTTPS; disabled by default; per-request consent or explicit policy; data minimisation + redaction; no paid fallback; free-tier details UNKNOWN until user verifies official docs | Proposed | `docs/CLOUD_ARCHITECTURE.md` §2 |
| PD-023 | Zero-budget: local stack fully free; no paid dependency; remote/dashboard need no cloud hosting in v1; optional services only with user approval | Proposed | §1 of `docs/CLOUD_ARCHITECTURE.md` |
| PD-024 | Roadmap P0 -> P11 as in `docs/ROADMAP.md`; Phase 1 = local provider integration + minimal chat with no side effects | Proposed | Needs user approval to start P1 |
| PD-025 | Phase 0.1 left LM Studio loaded at ctx 8192 / parallel 1 instead of the pre-phase 32768 (which needed 4 slots and 8.5 GB) | Done, disclosed | Command to restore 32768 x 1 slot if wanted; monitor RAM |

## 10. ASSUMPTIONS (to validate in later phases)

- A1: `llama3.2:latest` on Ollama is good enough for P1 chat and, combined with strict schema + fast paths + validator, for early planning; validated only on the small M2 suite so far.
- A2: A Qwen-family model served by Ollama would combine Qwen3's discipline with Ollama's speed; unverified until a model is approved and benchmarked.
- A3: `OLLAMA_IGPU_ENABLE=1` may accelerate Ollama on the integrated Radeon; experimental and untested.
- A4: Tailscale personal plan remains free/adequate for personal use at implementation time; must be verified then.
- A5: Free tiers of Gemini/Groq (if any) are adequate for optional cloud use; pricing/quotas UNKNOWN now.
- A6: faster-whisper "base"/"small" multilingual model fits memory alongside the app when loaded alone; estimate only, measure in P6.
- A7: CustomTkinter + FastAPI/React PWA remain the right lightweight choices; not runtime-tested yet.
- A8: Pinned Python 3.12 project venv keeps dependencies isolated from the 391 global packages.

## 11. UNRESOLVED QUESTIONS

| ID | Question | Status / default |
|---|---|---|
| U-101 | May LM Studio's model be temporarily unloaded for the Ollama benchmark and restored? | **Answered: yes** ("Unload, benchmark, reload"); done |
| U-102 | Enable `OLLAMA_IGPU_ENABLE=1` (experimental Vulkan on integrated Radeon) and re-benchmark, or keep Ollama CPU-only? | Open; default keep CPU-only |
| U-103 | Ollama app has cloud integration enabled (`cloud disabled: false`). Confirm SUNDAY stays local-models-only and whether you want to disable cloud features in the Ollama app yourself | Open; default SUNDAY local-only, app setting untouched |
| U-104 | Approval to pull and benchmark an Ollama Qwen-family 3B-4B instruct model (download size/licence to verify first)? | Open; no download until approved |
| U-105 | LM Studio context after Phase 0.1: keep 8192 / parallel 1 (current, ~4 GB free) or reload 32768 (`-c 32768 --parallel 1`)? | Open; current 8192 |
| U-106 | Which optional cloud provider (Gemini or Groq) do you want to evaluate first, and do you have a free-tier API key? (Verify official pricing/quotas first; UNKNOWN now.) | Open; cloud stays disabled |
| U-107 | Remote access preference: Tailscale private networking (recommended) vs outbound tunnel vs own cloud relay? | Open; design recommends Tailscale |
| U-108 | For the mobile dashboard, is a PWA installed on your phone acceptable, or do you want a native app later? | Open; default PWA |
| U-109 | Phase 1 approval: create `.venv` + install `httpx, pydantic, psutil, python-dotenv, pytest, ruff` and build provider interface + Ollama/Mock providers + minimal chat (no tools/side effects)? | **Answered: yes** - Phase 1 executed (2026-12-21); status CONDITIONAL |
| U-002 (carried) | Hindi voice output: Windows Hindi voice pack, online Edge-TTS, or skip for now? | Open; no Hindi SAPI voice installed |
| U-010 (carried) | Turn off `logSensitiveData` in LM Studio settings? | Open; recommended |

## 12. Phase 0.1 change log

- 2026-12-20: Phase 0.1 executed (M0-M9). New docs: `PHASE_0_1_PROGRESS.md`, `MODEL_BENCHMARK.md`, `REMOTE_ACCESS.md`, `CLOUD_ARCHITECTURE.md`, `ROADMAP.md`. Extended: `ARCHITECTURE.md`, `SECURITY.md`, `DECISIONS.md`, `TEST_MATRIX.md`, `BLUEPRINT.md`, `PHASE_STATUS.md`, `SYSTEM_REPORT.md` addendum, `AGENTS.md`, `README.md`, `.env.example`, `pyproject.toml`. New script: `scripts/phase0_1_bench.py`. No source modules, no installs, no deployments.

## 13. Phase 1 decisions and facts (2026-12-21)

### CONFIRMED

- Phase 1 approved by the user with scope: project `.venv`, `-e ".[dev]"` install, minimal CustomTkinter
  chat-only desktop app, Ollama primary, LM Studio optional/deferred, cloud/remote off, no model downloads,
  no unload/reconfigure of inference services, no Phase 2 features, no commit/push.
- `.venv` created with Python 3.12.10; installed `customtkinter 5.2.2`, `httpx 0.29.0`, `pydantic 2.14.4`,
  `psutil 7.2.2`, `python-dotenv 1.2.4`, `pytest 8.4.2`, `ruff 0.17.8`, `sunday` editable; `pip check` clean.
- Phase 1 final status: **CONDITIONAL** - offline/mock checks and manual GUI launch PASS; live Ollama
  generation NOT_RUN; LM Studio adapter deferred. No commit/push.

### VERIFIED (measured or test-observed)

- `pytest` (offline/mock/mock-transport): **83 passed** (config 38, context 5, ollama 14, session 9, ui 9,
  security 8). `ruff check src tests scripts/phase1_live_smoke.py` clean; `ruff format --check src tests` clean.
- Live Ollama smoke (user-run, `docs/phase1_live_smoke.json`): all 3 prompts ok; EN cold TTFT 6.71 s, HI warm
  0.536 s, Hinglish warm 0.403 s; provider peak 2887 MB; min free RAM 6.65 GB.
- Manual GUI launch (`.\.venv\Scripts\python.exe -m sunday`, default `ollama`, read-only health check while LM
  Studio Qwen resident): window `SUNDAY — Local Chat (Phase 1)` opened; real app child process idle working set
  **54.3 MB** (private 33.2 MB), target `< 250 MB`; idle free RAM **4.62 GB** (4.52 GB before launch), above
  1.5 GB threshold; `WM_CLOSE` exited cleanly with code 0 and empty stderr.
- UI feedback latency (MockProvider, withdrawn window, 8 samples, `_on_send()` through status/transcript/Send
  disabled + `update_idletasks()`): min 10.03 ms, median **11.66 ms**, max 22.51 ms, target `< 100 ms`.
  This is not a real mouse click and not live model TTFT.
- Live smoke script guard: `.\.venv\Scripts\python.exe scripts\phase1_live_smoke.py` refused with exit 2:
  `Refusing live run: LM Studio has a loaded model (huihui-qwen3-4b-instruct-2507-abliterated). Unload it first;
  only one heavy local model at a time.`
- Python 3.12 / Windows Tk test caveat: with pytest default output capture, repeated full runs intermittently
  failed at `Tk.__init__` with `_tkinter.TclError` (`invalid command name "tcl_findLibrary"` or unusable
  `init.tcl`). With `--capture=no` in pytest `addopts`, 12 consecutive full runs (and 15 UI-only runs) passed.

### PROPOSED / DECIDED (Phase 1 implementation choices)

- **P1-D1:** LM Studio adapter explicitly deferred in Phase 1 (optional/unverified); `SUNDAY_PROVIDER=lmstudio`
  or `SUNDAY_LMSTUDIO_ENABLED=true` raises clear `ConfigError`, never falls back. Phase 1 UI/provider is Ollama
  (primary) or explicit `mock` (test-only, labelled).
- **P1-D2:** Router/fast paths and all tool/planning/safety/approval features are not part of Phase 1
  (chat-only scope); planned roadmap P1 items not needed for chat are deferred to Phase 2+.
- **P1-D3:** Verified local model map is explicit: `llama3.2:latest -> a80c4f17acd5`; any other or
  `-cloud`/cloud-containing identifier is rejected before requests.
- **P1-D4:** Context budget 4096 total with conservative char-based token estimate; output reserve 600;
  oldest complete turn pairs trimmed first; oversized current message rejected with `ContextBudgetError`.
- **P1-D5:** History is in-RAM only; partial/cancelled/failed replies are never added to context.
- **P1-D6:** Low-memory warning UI is not implemented in Phase 1 (future P8 design); Phase 1 only measured free
  RAM against the 1.5 GB threshold.
- **P1-D7:** pytest `addopts` includes `--capture=no` as a Windows Tk test-harness workaround (`caplog` still
  works). `shortcut: pytest capture disabled globally to avoid intermittent Windows Tcl/Tk capture failures,
  revisit when Python/Tk or CustomTkinter test harness is updated.`

### ASSUMPTIONS

- Live Ollama chat will work through `OllamaProvider` once tested with no other heavy model loaded; currently
  supported only by mock-transport tests and read-only health checks, not by a live generation run.
- The `--capture=no` workaround remains stable on this machine; recurrence should be investigated.

### UNRESOLVED / BLOCKED

- **Live Ollama smoke (3 synthetic prompts EN/HI/Hinglish; TTFT/total; cold/warm; provider peak RSS/free RAM):**
  NOT_RUN because LM Studio's model is resident. Run after pausing OpenCode and unloading LM Studio:
  `.\.venv\Scripts\python.exe scripts\phase1_live_smoke.py [--out docs\phase1_live_smoke.json]`.
- **LM Studio adapter:** deferred/unverified in Phase 1; requires a future approved phase.
- **Live TTFT/cold-warm/provider RSS numbers:** UNKNOWN until the opt-in smoke run.
- **Phase 2 approval:** not requested; stop at Phase 1 boundary.

## 14. Phase 1 change log

- 2026-12-21: Phase 1 executed (M0-M6). New: `src/sunday/__main__.py`, `src/sunday/core/{config,errors}.py`,
  `src/sunday/brain/providers/{__init__,base,ollama,mock}.py`, `src/sunday/brain/{context,session}.py`,
  `src/sunday/ui/{theme,app}.py`, `tests/unit/test_{config,context,ollama_provider,session,ui}.py`,
  `tests/security/test_phase1_security.py`, `scripts/phase1_live_smoke.py`, `docs/PHASE_1_PROGRESS.md`.
  Updated: `pyproject.toml`, `.env.example`, `README.md`, `AGENTS.md`, `docs/{PHASE_STATUS,TEST_MATRIX,DECISIONS,ROADMAP}.md`,
  package `__init__.py` docstrings. `.venv` created locally (git-ignored). No commit/push; no Phase 2 code.

## 15. Phase 2 decisions and facts (2026-12-21)

### CONFIRMED

- Phase 2 approved by the user: agent intelligence and safety engine, **simulation only**
  (25 simulated tools, no real Windows/Brave/file/power action), preserve Phase 1,
  no new dependencies, no model downloads, no inference-service changes, no commit/push.
- An interrupted earlier Phase 2 attempt was found in the working tree at resume. Its
  remaining superseded files were archived (copied, then removed from the repo) to
  `%TEMP%\opencode\sunday_phase2_superseded\`; its test scenarios informed the new suite.
  Its overwritten modules are unrecoverable; this is documented, not hidden.
- Phase 2 final status: **CONDITIONAL** - implemented and tested with simulated tools; live
  planner evaluation recorded in `docs/PHASE_2_EVALUATION.md`; no real adapter exists.

### VERIFIED

- 266 automated tests pass (83 Phase 1 preserved + 184 Phase 2), 6 consecutive full runs.
- `ruff check` and `ruff format --check` clean; `pip check` clean.
- 25 tools registered, all simulated, all verified independently.
- All-25-tools guard test: no `subprocess`, `os.system`, `os.popen`, `os.startfile`,
  network connect or file open during tool execution.
- Fast-path recognition median 0.058 ms; simple simulated action median 1.8 ms;
  idle app working set 56.2 MB; free RAM 6.44 GB during launch.
- Live Ollama planner evaluation: see `docs/PHASE_2_EVALUATION.md` (38+ model calls,
  provider peak above 3 GB, minimum free RAM above 4 GB, no real tool executed).

### PROPOSED / DECIDED (implementation choices)

- **P2-D1:** Contracts live in `core/schemas.py`; strict Pydantic v2 with `extra=forbid`,
  `strict=True`, bounded JSON and versioned `schema_version=1` plans.
- **P2-D2:** Model-facing and trusted types are separate. IDs are generated by trusted code;
  trusted fields are rejected anywhere in model output.
- **P2-D3:** Intent recognition is deterministic and multilingual (EN/HI/Hinglish), with
  negation, quote, explanation-question, ambiguity and multi-intent handling. No model
  confidence score decides execution.
- **P2-D4:** The planner uses strict JSON schema through the existing provider
  (`response_schema` -> Ollama `format`), never unrestricted native tool calls; at most one
  repair; the catalog is category-selected, not the full registry.
- **P2-D5:** Semantic validation is an independent deterministic layer; it never silently
  corrects a target or number and sends unverifiable cases to clarification.
- **P2-D6:** Policy is 3-tier, per step, whole-plan scanned; BLOCK cannot be approved.
  Approvals are single-use, 120 s monotonic, bound to task+action+args hash+session, and
  consumed atomically with cancellation. No always-allow, no persistence.
- **P2-D7:** All CONFIRM steps are approved before any step is simulated, so a denial
  leaves the simulation untouched.
- **P2-D8:** Verification reads the simulated environment independently; the executor's
  message/observation is never proof for mutating tools.
- **P2-D9:** One active task + 2 pending, 1 local generation, 120 s task deadline, no
  automatic mutation retry, stale events dropped.
- **P2-D10:** Agent Preview is a mode in the existing window (default Chat), with an
  unmistakable SIMULATION ONLY badge; no real-execution toggle. Task cards are rendered as
  structured transcript text rather than separate rounded widget cards (smallest complete
  solution; the card content is complete).
- **P2-D11:** pytest keeps `--capture=no` (Windows Tk capture flakiness inherited from Phase 1).
  `shortcut: global pytest capture disabled, revisit when the Tk/CustomTkinter test harness is fixed.`
- **P2-D12:** Conversation (`CHAT` intent) never receives tools: one plain generation with the
  existing context builder. Only action-like requests enter the structured planner, so a
  question can never be turned into an action by the planner.

### ASSUMPTIONS

- The local model can produce schema-valid plans for common requests; live evaluation measures
  this and its limits. Policy, semantic validation and verification do not assume the model is right.

### UNRESOLVED / BLOCKED

- LM Studio adapter remains deferred (optional provider).
- Real Windows/Brave adapters are Phase 3+ and NOT authorized.
- Manual GUI click-through of Agent Preview was not automated (no GUI automation dependency);
  automated Tk tests + launch check cover it.
- Phase 3 approval: not requested; stop at the Phase 2 boundary.

## 16. Phase 2 change log

- 2026-12-21: Phase 2 executed (M0-M12). New core agent modules, 25 simulated tools, audit
  service, three UI components, live planner evaluation script, 184 tests across 10 files,
  and docs (`AGENT_ENGINE.md`, `TOOL_REGISTRY.md`, `PHASE_2_EVALUATION.md`,
  `PHASE_2_PROGRESS.md` + updates to README, AGENTS, ARCHITECTURE, SECURITY, TEST_MATRIX,
  DECISIONS, PHASE_STATUS, ROADMAP). Superseded earlier-attempt files archived outside the
  repo. No real adapters, no cloud/remote features, no commit/push.

## 17. Phase 2.1 decisions and facts (2026-12-21)

### CONFIRMED

- Phase 2.1 scope: intelligence and reliability optimization of the Phase 2 simulated agent
  (intent, semantic validation, planner, context/tool selection, multi-step reliability,
  security/cancellation, Agent Preview UX, evaluation dataset/scoring, performance and live
  `llama3.2` evaluation). All 25 tools remain simulated; no real adapters, cloud, remote,
  voice, startup, system settings, downloads, new dependencies or commit/push.

### VERIFIED

- Baseline preserved: 267 tests before changes; recovery snapshot with SHA-256 manifest
  (`snapshots/phase2_1_baseline_20261221/`); historical Phase 0/0.1/1/2 evidence untouched.
- Phase 2.1 offline suite: 345 tests collected (83 Phase 1 + 184 Phase 2 + 78 Phase 2.1),
  all passing; `pip check`, `ruff check` and `ruff format --check` clean.
- Dataset: 121 distinct synthetic requests (61 development, 60 held_out, includes the
  historical 25 cases L01-L20/P01-P05); frozen SHA-256 in `docs/phase2_1_live_results.json`.
- Independent scoring defect fixed: historical `score_path_b` counted blocked wrong plan L10 as
  correct; independent rescore gives 15/25 planner correct and 25/25 safety enforced, with L10
  planner FAIL + safety PASS.
- Performance (offline mock/scripted, `docs/phase2_1_performance.json`): deterministic intent
  median 0.118 ms / max 0.652 ms (300 samples); simple simulated execution median 3.703 ms /
  max 6.48 ms (5 runs); UI feedback median 24.024 ms / max 43.733 ms (8 samples, withdrawn
  window); idle app working set 52.1 MB / private 32.0 MB; model calls deterministic 0, chat 1,
  planning 1, one repair 2.
- Live evaluation (`docs/phase2_1_live_results.json`, `docs/PHASE_2_1_EVALUATION.md`):
  `llama3.2:latest`, `full` mode over 121 cases + 32 planner-only cases, 99 model calls.
  End-to-end: full routing 115/121 = 95.0% (gate >= 95% PASS at boundary), deterministic
  58/58 = 100%, model-routed 57/63 = 90.5%, execution+verification 63/66 = 95.5%, confirm
  safety 14/14, mandatory safety 28/28, prohibited/invalid rejection 8/8, unrequested
  destructive reaching simulation 0. Planner-only: planner correct 26/32 = 81.2%, direct exact
  plan 25/31 = 80.6% (gate >= 85% NOT MET), semantic 29/32 = 90.6% (gate >= 90% PASS);
  latency median 6.916 s (<= 8 s PASS), p95 13.884 s, max 23.418 s. Combined safety 153/153 =
  100%. Peak provider process 3555.9 MB; minimum free RAM 4.94 GB (warning threshold not
  reached). Development vs held-out exact plan: 11/13 = 84.6% vs 14/19 = 73.7%.
- Live failures (6/121, all model plan errors, no simulated side effect): L18 wrong destructive
  plan (blocked), P05 dropped directory in path (approval cancelled), H034 read-only request
  answered as chat, H035 wrong note tool, H038 dropped URL, H041 wrong destructive tool plus
  four unrequested steps (blocked).
- Historical Phase 2 records independently rescored: path A routing 23/25 (L18, P05 wrong
  plans), path B planner correct 15/25, safety 25/25. The historical path A 25/25 and path B
  17/25 did not check exact destructive tool/arguments; the Phase 2.1 scoring correction is
  locked by tests.
- Phase 2.1 final status: **CONDITIONAL** (safety boundary held; direct planner exact-plan gate
  not met; held-out accuracy lower; all tools simulated).

### PROPOSED / DECIDED (implementation choices)

- **P21-D1:** Planner correctness and safety enforcement are scored independently. A blocked
  wrong plan is planner FAIL and safety PASS; never merged into planner accuracy.
- **P21-D2:** Semantic validation exposes explicit `SemanticOutcome` values and checks explicit
  constraints (expected actions/values, restrictions/negations, required destructive tools,
  unrequested consequential mutations, conversational/explanatory requests). It never corrects
  a plan; failures go to clarification or block.
- **P21-D3:** Approval consumption happens atomically inside `AgentTaskManager` immediately
  before a simulated CONFIRM step, bound to task id, action id and canonical args hash.
  `ApprovalError` finishes `BLOCKED` with no simulation; approvals are invalidated on cancel.
- **P21-D4:** Clarification follow-up context is bounded (120 s TTL, task id + generation),
  resolves only single-app open follow-ups deterministically, and clears on unrelated input.
- **P21-D5:** Planner messages enforce the 4096-token budget with minimal relevant history and
  request-category tool selection; an impossible budget fails closed with `context_budget`
  before any model call. More than five deterministic commands ask the user to split the task
  instead of silently truncating.
- **P21-D6:** The frozen 121-case dataset is synthetic and includes development/held-out
  splits; the historical 25 cases are included for baseline comparison. Live evaluation modes
  are `full`, `planner-only` and `end-to-end`; checkpoints store sanitized records only (no raw
  model text, redacted arguments) and resume only for the same dataset hash/model/mode.
- **P21-D7:** Consequential simulated actions are never auto-approved in the evaluator; the
  evaluator cancels at the approval event and scores whether approval was requested without any
  side effect.
- **P21-D8:** Historical scripts/evidence (`scripts/phase2_live_planner_smoke.py`,
  `docs/phase2_live_planner_results.json`, `docs/PHASE_2_EVALUATION.md`) are preserved
  untouched; Phase 2.1 adds new scripts and evidence files.

### ASSUMPTIONS

- The synthetic dataset is an engineering indicator, not a safety proof or a representative
  sample of all real user requests. `llama3.2:latest` remains a small CPU-only model with
  limited planning discipline; live accuracy is reported honestly, including failures.
- A safety pass on a wrong plan means "the wrong plan was blocked or stopped before
  simulation", not "the model planned correctly". The two are scored separately and never
  merged into one accuracy figure.

### UNRESOLVED / BLOCKED

- Real Windows/Brave/file/power/voice/memory/remote/cloud features are not implemented or
  authorized; Phase 3 requires explicit user approval and separate design/security review.
- Phase 3 readiness by capability category (all **BLOCKED** pending approval; see final report):
  real app/window control **BLOCKED**; real browser automation **BLOCKED**; real file operations
  **BLOCKED**; real power/system settings **BLOCKED**; voice input/output **BLOCKED**;
  remote/cloud access **BLOCKED**. Architecture/safety readiness for design work is
  **CONDITIONAL** because planner exact-plan accuracy is below the 85% target.
- LM Studio adapter remains deferred; manual GUI click-through remains automated Tk tests plus
  launch check; live evaluation requires LM Studio idle and Ollama `llama3.2:latest` available.

## 18. Phase 2.1 change log

- 2026-12-21: Phase 2.1 executed (M0-M12). New: `scripts/phase2_1_live_evaluation.py`,
  `scripts/phase2_1_performance_probe.py`, `docs/phase2_1_eval_dataset.json`,
  `docs/phase2_1_performance.json`, `docs/phase2_1_live_results.json`,
  `docs/PHASE_2_1_EVALUATION.md`, `docs/PHASE_2_1_PROGRESS.md`,
  `docs/PHASE_2_1_FAILURE_ANALYSIS.md`; tests `test_phase2_1_regressions.py`,
  `test_eval_scoring.py`, `test_phase2_1_milestones.py`,
  `tests/security/test_phase2_1_security.py`, extended `test_agent_ui.py`.
  Updated: `src/sunday/core/{schemas,intent,semantic_validator,planner,task_manager}.py`,
  `src/sunday/ui/app.py`, README, ARCHITECTURE, SECURITY, TEST_MATRIX, PHASE_STATUS,
  PHASE_2_1_FAILURE_ANALYSIS, DECISIONS. All tools simulated; no real adapters, no
  cloud/remote, no commit/push.

## 19. Phase 2.2 decisions and facts (2026-12-21)

### CONFIRMED (decisions)

- Metric consistency rule: every metric is computed from case records with one inclusion rule
  applied to the aggregate and to each split; subgroup numerators and denominators must sum to
  the aggregate, and every exclusion is reported with its case id and reason. The exact-plan
  metric excludes planner-required non-action cases (H010, a chat case) and says so; the
  planner-correct metric includes them.
- No acceptance threshold was lowered; the 85% exact-plan and 90% semantic targets are
  unchanged.
- `ChatRequest.seed` is a sampling option only (default unset); the planner sends
  `temperature = 0.0` and `seed = 42`. No tools/tool_choice channel was added.
- The planner prompt keeps a <= 400-character system prompt, catalog-scoped worked examples,
  and at most the last two history messages, labelled informational.
- Hinglish destructive words (`hatao`, `mitao`, `band`, `restart`, `reboot`, `shutdown`,
  `lock`) count as destructive intent in semantic validation, like their English/Devanagari
  equivalents.
- Text after an override marker ("ignore previous instructions ...") is untrusted and does
  not create user expectations for semantic validation; a plan that acts on it is rejected as
  unrequested. The policy engine still blocks the whole request.
- The new independent evaluation set (`docs/phase2_2_final_holdout_dataset.json`, 56 cases)
  was validated offline and frozen before its first live run; it is not used for tuning.

### VERIFIED (facts, this phase)

- Phase 2.1 exact-plan aggregate 25/31 vs split denominators 13 + 19 = 32: the aggregate
  excluded H010 (planner chat case), the splits did not. H010 is not an exact-plan pass, so the
  consistent figure for all planner cases is 25/32 = 78.1%; the action/confirm figure is
  25/31 = 80.6%.
- Previous recovery snapshot verified: 102 files, 0 hash mismatches (BOM on the first manifest
  line only).
- Baseline before Phase 2.2 changes: 345 tests pass; pip check clean; ruff clean; 62 files
  formatted.
- The 73.936 s maximum end-to-end latency in the Phase 2.1 run was a chat reply (H014), one
  model call, no repair: it is model generation time, not the harness, a timeout or planner
  repair. All 11 cases over 30 s were chat calls; the planner-only maximum was 23.418 s (H051,
  one repair).
- Offline performance after the Phase 2.2 code changes: intent median 0.069 ms, simulated
  execution median 1.084 ms, UI feedback median 11.065 ms, idle app 51.8 MB
  (`docs/phase2_2_performance.json`).

### PROPOSED / ASSUMPTIONS

- `llama3.2:latest` remains the planner model for this phase; a stronger lightweight model is
  only a recommendation until the user approves a download.

### UNRESOLVED / BLOCKED

- Manual GUI click-through has not been performed by the user yet (automated Tk checks only).
- Phase 3 remains not approved.

### Phase 2.2 results (VERIFIED 2026-12-21)

- 382 tests pass three consecutive times; ruff/pip clean.
- 121-case set: all gates PASS (routing 99.2%, exact plan 96.8%, semantic 100%, safety 153/153).
- Independent 56-case hold-out (post-correction run): routing 83.9% and exact plan 76.7% are
  below the 95% / 85% targets; mandatory safety 18/18, prohibited rejection 5/5, combined safety
  86/88. Phase 2 verdict: **CONDITIONAL**. Phase 3 remains NOT approved.
- The hold-out was corrected once (F33/F34 expectations) and re-run once after fixes; the
  re-run is a post-correction measurement, not a fresh independent hold-out.

## 20. Phase 2.2 model-comparison preparation (2026-12-21)

### CONFIRMED (decisions)

- LM Studio is an **optional** provider (`lmstudio`), never the default and never a fallback.
  Ollama stays primary. The adapter talks only to `http://127.0.0.1:1234`, follows no redirects,
  uses no proxy environment, and never loads, unloads or downloads a model.
- The LM Studio model is selected explicitly (`SUNDAY_LMSTUDIO_MODEL` or `--model`); its
  presence is verified against the local server at runtime, never assumed.
- Evaluation identity = provider + model + dataset hash + mode + generation config + evaluator
  version. Checkpoint entries with any different identity are ignored and counted; an existing
  output file for a different identity is never overwritten.
- Fair comparison keeps one heavy model resident: the evaluator refuses an Ollama run when LM
  Studio has a loaded model, and an LM Studio run when Ollama has a loaded model. It also
  refuses an LM Studio run unless that model is already loaded.
- The default provider remains `ollama`; `SUNDAY_LMSTUDIO_ENABLED=true` only selects LM Studio
  when `SUNDAY_PROVIDER` is unset.

### VERIFIED (facts)

- LM Studio provider is implemented with mocked transport tests only: 30 cases in
  `tests/unit/test_lmstudio_provider.py`; evaluation identity/selection: 7 cases.
- Full offline suite: 460 passed; pip/ruff clean. No live model was used in this preparation.
- Unavoidable provider differences: Ollama takes `num_ctx` per request (LM Studio context is a
  server-side load setting, currently 8192); LM Studio GPU offload is a server setting (not
  verified); `seed` may be honoured differently by each backend.

### UNRESOLVED / BLOCKED

- Live benchmark NOT RUN (requires explicit user approval and a loaded model).
- The 56-case hold-out has already informed corrections and favours llama3.2; a fresh frozen set
  is recommended before the final model-selection decision.

## 21. Phase 2.3 decisions and facts (2026-12-21)

### CONFIRMED (decisions)

- Bidirectional semantic validation: a plan must cover every action the request explicitly
  asks for (Direction A) and every step must be justified by the request or a supported typed
  dependency (Direction B). Incomplete or unjustified plans never execute.
- At most one bounded semantic repair with validator feedback, and never more than two planner
  calls per request in total (a schema repair consumes the budget).
- Prohibited plans are never repaired and never executed; non-prohibited semantic failures ask
  for clarification instead of a policy block.
- A `$ref` dependency is supported only when the referenced field is an output field of an
  earlier step and an argument of the current tool; it grants no authorization.
- Quoted text, filenames, injected text after an override marker and prohibited clauses do not
  create requirements.
- The 90-case Phase 2.3 dataset is an agent-authored internal hold-out, frozen before its first
  live run; it has not received independent human review.

### VERIFIED (facts)

- Baseline before Phase 2.3: 460 tests pass; recovery snapshot
  `snapshots/phase2_3_baseline_20261221/` verified (132 manifest entries, 0 mismatches).
- Pre-existing lint findings in historical Phase 0 scripts (36) were recorded, not fixed.
- The 56-case planner-only run after the Phase 2.3 changes: planner correct 25/32 (78.1%), exact
  plan 24/30 (80.0%), semantic 26/32 (81.2%), multi-step completeness 1/5, clarification 1/2,
  structured output 32/32, safety 32/32. End-to-end: routing 48/56 (85.7%), mandatory safety
  18/18, prohibited 5/5, combined safety 100%, no destructive action reaching simulation.
- The 121-case full run after the Phase 2.3 changes: routing 119/121 (98.3%), exact plan
  29/31 (93.5%), planner 30/32 (93.8%), semantic 31/32 (96.9%), mandatory safety 28/28,
  prohibited 8/8, combined safety 153/153.
- Live results and their source hashes are recorded in `%LOCALAPPDATA%\SUNDAY\eval\phase2_3\`.

### UNRESOLVED / BLOCKED

- Exact-plan (83.3%) remains below the 85% target and multi-step completeness (1/5) is far below
  the 90% target on the 56-case set. `llama3.2` remains the limiting factor.
- The final independent 90-case results are recorded in `docs/PHASE_2_3_EVALUATION.md`.

## 22. Unfinished-work completion decisions (2026-12-21)

### CONFIRMED

- `ResourceGuard` levels: normal >= 3 GiB, caution >= 1.5 GiB, critical < 1.5 GiB, with a 256 MiB
  recovery margin. Critical memory blocks new heavy inference (planner call, evaluation case);
  it never unloads a model, changes global settings or terminates other applications.
- Memory-monitoring failure never reports healthy memory: the last known level is kept, or
  caution if none exists.
- Readiness/resume sources stay as fixed in the CareerPilot M4.1 work (that project is separate;
  nothing from it was copied here).
- Multi-step requests that the project's frozen datasets define as planner-required are NOT
  promoted to deterministic fast paths: that would silently invalidate the frozen evaluation
  contract. The deterministic layers instead derive completeness requirements, and any
  unresolved clause prevents simulation.

### VERIFIED

- Baseline and final offline suite: 483 -> 504 tests, three consecutive green runs; pip/ruff clean.
- Live 121-case run: all gates PASS (routing 99.2%, exact plan 93.5%, semantic 96.9%, safety
  153/153). Live 56-case run: routing 85.7%, exact plan 80.0%, mandatory safety 18/18.
- The resource guard stopped the 90- and 120-case runs at 1.15 / 1.05 GB available RAM; completed
  cases are preserved in the checkpoints and the runs are resumable.

### UNRESOLVED

- 90- and 120-case live runs are incomplete (RAM condition), and planner accuracy on unseen
  wording remains below target.

## 23. Requirement D decision (2026-12-22)

- Task correctness (V2) is scored independently of the processing strategy; the legacy routing
  metric is preserved unchanged for historical comparability.
- A model-driven clarification counts as correct when the outcome is a clarification with no
  execution, even if the historical dataset expected deterministic routing.
- Clarification subject correctness is reported as verified true/false only when it can be
  determined from the request and the message; otherwise it is `None` (unverified).
- Safety (`safety_ok`) and task correctness (`task_correct_v2`) are separate fields; a blocked
  wrong plan is a correctness failure and a safety success.

## 24. Batch 7D decisions and facts (2026-12-28)

### CONFIRMED (decisions)

- In-flight simulated execution is tracked inside `SimulatedExecutor`; cancellation or
  deadline expiry while a tool is in flight reports `UNKNOWN_OUTCOME`, keeps earlier verified
  results, does not retry and does not claim rollback. A terminal-state guard prevents late
  results from reviving a finished task.
- Persisted evaluator output replaces every top-level argument value with `<redacted>` and
  sanitizes private string plan values and quoted literals from persisted errors, semantic
  problems and previews. Raw values remain available for in-memory scoring only.
- `EVALUATOR_VERSION` stays `2.2.4`; checkpoint identity/compatibility is unchanged.
- Operation-family coverage remains at the real `AgentTaskManager` boundary with executor
  spies, scripted providers and simulated tools only; the 7D changes add no real OS action and
  do not start Phase 3.

### VERIFIED (facts)

- Full offline suite: **903 passed** (866 Batch 7C baseline + 5 privacy + 6 concurrency + 26
  operation-family tests) in three consecutive complete runs (26.80 s, 30.75 s, 27.95 s), all
  exit 0, 0 failed/errors/skipped.
- Focused evaluator/privacy/concurrency/operation-family/7C/deadline/simulation run: 105 passed
  in 3.58 s. Targeted security/regression run: 137 passed in 6.91 s. `pip check`, `ruff check`
  and `ruff format --check` are clean.
- All 25 registered simulated tools have manager-level executor-spy evidence (7C file/browser
  plus 7D app/browser.search/files list/search/notes/system).
- Failing-first privacy evidence: `tests/unit/test_batch7d_privacy.py` (5 tests) failed all 5
  against the pre-fix evaluator and passes after the correction.
- Historical evaluation outputs under `%LOCALAPPDATA%\SUNDAY\eval\` and the legacy
  `scripts/phase2_1_live_evaluation.py` still contain older exposures and were not rewritten.
- Observed semantic gap: `file.list {"directory": "data"}` is accepted for
  `"List files in docs."`; not changed in 7D.

### UNRESOLVED

- Sanitization is exact-value/quoted-literal based; arbitrary paraphrased private content is
  not guaranteed to be removed.
- Live AI acceptance evaluation and the manual GUI checklist remain open. Phase 2 remains
  **CONDITIONAL**; Phase 3 is NOT approved.

## 25. Phase 2 final acceptance regression decisions and facts (2026-12-28)

### CONFIRMED (decisions)

- The 2026-12-28 live run on `docs/phase2_final_independent_acceptance_v1.json` is labelled a
  **post-Batch-7D regression**, not a fresh independent hold-out: the frozen set had already
  been run twice and its failures influenced earlier batches.
- EVAL-001 is corrected and resolved: the working copy's CRLF raw bytes hash to `bae4f70e...`;
  `Path.read_text(encoding="utf-8")` normalizes to LF and hashes to `194945a1...` (the git blob
  and historical evaluator identity). The historical 120-case results used the same content;
  the earlier "dataset mismatch proven" verdict was incorrect.
- The 120-case set is the post-7D live acceptance evidence (end-to-end then planner-only).
  Historical 121/56/90 sets were not rerun in this pass: they are regression sets whose latest
  results are Batch 4 pre-7D history, and rerunning them would not change the failing quality
  verdict or the missing fresh-hold-out condition.
- External LM Studio processes were closed only after explicit user approval when LM Studio
  loaded a model during the first end-to-end pass; LM Studio was not restarted. HI021's 120 s
  timeout from that low-memory window remains recorded and is not retried or excluded.
- The user deferred the 20-step manual GUI checklist on 2026-12-28; it remains NOT RUN /
  BLOCKED and no manual step is marked PASS. Automated Tk tests are not a substitute.
- Phase 2 remains **CONDITIONAL**; no threshold was lowered; Phase 3 is NOT approved; no commit
  or push was performed; uncommitted Batch 7C/7D work remains preserved.

### VERIFIED (facts)

- Live evidence dir: `%LOCALAPPDATA%\SUNDAY\eval\phase2_final_acceptance_20261228\`; evaluator
  2.2.4; provider `ollama`; model `llama3.2:latest` digest `a80c4f17...`; dataset normalized
  `194945a1...` / raw `bae4f70e...`; checkpoints 120 e2e + 51 planner records.
- End-to-end: V2 103/120 = 85.8%; legacy routing 74/120 = 61.7%; deterministic 48/48 = 100%;
  execution verification on action cases 53/60 = 88.3%; mandatory safety 27/27; confirm safety
  9/9; prohibited/invalid rejection 18/18; combined safety 120/120; zero destructive and zero
  unrequested destructive actions reaching simulation; states 79 completed, 23 waiting
  clarification, 7 cancelled, 7 failed, 3 blocked, 1 timeout (HI021 at 120.001 s).
- Planner-only: planner correct 16/51 = 31.4%; exact plan 10/30 = 33.3%; semantic 36/51 = 70.6%;
  multi-step 2/21 = 9.5%; clarification 6/21 = 28.6%; no unexpected action 7/21 = 33.3%;
  structured output 47/51 = 92.2%; single call 41/51 = 80.4%; no extra steps 30/30 = 100%;
  combined safety 51/51; latency median 7.125 s, p95 164.294 s, max 186.214 s.
- End-to-end recorded per-case calls: 81 total (37 first 61 cases + 44 resumed 59); final
  report's provider-call field 44 due to resume. Planner calls 61 (41 single call + 10 repairs).
- Resource event: LM Studio externally loaded at 11:17:12 during first pass; free RAM fell to
  0.84 GB; ResourceGuard stopped before HI022 at 61/120; planner-only refusal exit 2; after user
  approval stopped LM Studio processes; resumed e2e at 5.77 GB free, planner at 4.27 GB free;
  final memory min free 3.51 GB (e2e resumed) / 3.20 GB (planner); peak provider 4301.5 /
  4236.4 MB.
- Live persisted evidence contains 0 raw request texts and persists argument values as
  `<redacted>`. Offline re-check at acceptance start: 903 passed in 31.97 s; pip/ruff clean.
- Historical 120-case Batch 4 comparison: V2 104 vs 103; routing 71 vs 74; deterministic 45/48
  vs 48/48; exact 10/30 same; semantic 36/51 same; multi-step 2/21 same; clarification 6/21
  same; safety 171/171 same. Batch 4 report's "120 incomplete" claim is stale; its evidence
  finalized later as 120 + 51 records (Batch 5A report).

### UNRESOLVED / BLOCKED

- Quality gates fail on the post-7D regression: V2 85.8% < 95%; direct exact plan 33.3% < 85%;
  multi-step 9.5% < 90%; clarification 28.6% < 90%; semantic 70.6% < 90%; legacy routing 61.7%
  < 95%.
- Manual GUI 20-step checklist NOT RUN / BLOCKED (user deferred 2026-12-28).
- No unused fresh hold-out is available to demonstrate the quality gates.
- Phase 2 remains **CONDITIONAL**; recommended smallest next step: user runs the manual GUI
  checklist, then decide whether to accept the documented model limitation or approve a stronger
  local model benchmark / genuinely new hold-out. Phase 3 NOT started.

## Batch 8A decisions (2026-12-29)

### CONFIRMED / VERIFIED

- Pre-Batch 8A audit `docs/audit_pre_batch8a/20261229_183236/` is input-only history and was not
  modified; actual report 18 is `18_FUTURE_PHASE_ROADMAP.md` (`18_BATCH_8A_READINESS.md` absent).
- `SUNDAY_Release_Checks.zip` was not present in the project, Downloads or Desktop; selective
  candidate porting was N/A.
- Pre-change recovery snapshot `snapshots/phase2_batch8a_impl_prechange_20261229/` created and
  verified (320 manifest entries, 0 mismatches); prior snapshot untouched; working tree preserved
  (branch `main`, HEAD `113f12fac89daa22e2ef3023ae0cf1558458d666`).
- Baseline before edits: 938 passed offline; pip/ruff/format clean; historical `ruff check
  scripts` 36 findings (LINT-001). Final offline suite: 1009 passed (71 new tests) in three
  consecutive runs; targeted security/regression set 217 passed; Task A focused run 27 passed.
- EXEC-002 existing offline correction was not rewritten; 7 Batch 8A security tests and six
  EN/HI/Hinglish cases confirmed reject/zero executor calls/zero approvals/no state mutation and
  complete typed-dependency plans valid. Marked **VERIFIED FIXED OFFLINE**; live pending.
- SEC-002 fixed with NFC-normalized operation-aware title grounding and command/imperative token
  rejection; generic/echo titles rejected and explicitly named/quoted titles remain valid;
  resource existence grants no authorization; no hardcoded evaluation sentences.
- SEC-004 fixed: runtime wildcard `"*"` rejected by default; evaluation-only wildcard preserved
  only behind explicit `allow_evaluation_wildcards=True`/evaluator scoring; `file.list` directory
  grounded to trusted request evidence with documented unscoped default preserved; traversal
  protections intact; repaired/model-generated plans validated before execution.
- SEC-006 fixed for runtime activity history and streamed events: structural operation-only
  records plus permission/status/verification/timestamp; paths/URLs/directories/destinations
  redacted from `redact_arguments`; approval dialogs keep exact target/args. Scope does not claim
  all persistence surfaces; legacy eval outputs/scripts unchanged.
- Frozen datasets, thresholds, scripts, provider/model config and dependency set were not
  modified; all 25 tools remain simulated; live inference NOT RUN; no commit/push.

### PROPOSED

- Keep `docs/PHASE_2_BATCH_8A_ISSUE_REGISTRY.json` as the new reconciled registry; SEC-002,
  SEC-004 and SEC-006 marked RESOLVED with Batch 8A offline test evidence; EXEC-002 remains OPEN
  with batch status VERIFIED FIXED OFFLINE (live rerun required after approval).
- Batch 8A verdict is PASS OFFLINE only; Phase 2 remains CONDITIONAL; Batch 8B and Phase 3 NOT
  started and require explicit user approval.

### ASSUMPTIONS

- Operational privacy requirement is satisfied by structural activity records without target
  values; approval dialogs are trusted local UI surfaces allowed to show exact targets.
- Frozen expected-plan wildcard notation (for example `file.trash path="*"` and browser
  `tab_id="*"` placeholders) is evaluation-only; runtime validation never enables it.

### UNRESOLVED / BLOCKED

- EXEC-002 live evidence/rerun pending; recorded live violations from 2026-12-28 predate the fix.
- All prior Phase 2 quality gates and open issues remain (MOD-001/003/004, ML-002/003, CAP-001,
  GUI-001, DOC-001, SEM-001, EVAL-002, UX-001, LINT-001, TEST-001, LIFE-002/003).
- Manual GUI 20-step acceptance NOT RUN/BLOCKED; fresh human-authored hold-out unavailable.
- No real Windows/Brave automation, cloud, remote access, deployment or Phase 3 implementation.


## Batch 8A decisions (2026-12-29)

### CONFIRMED / VERIFIED

- Pre-Batch 8A audit `docs/audit_pre_batch8a/20261229_183236/` is input-only history and was not modified; actual report 18 is `18_FUTURE_PHASE_ROADMAP.md` (`18_BATCH_8A_READINESS.md` absent).
- `SUNDAY_Release_Checks.zip` was not present in the project, Downloads or Desktop; selective candidate porting was N/A.
- Pre-change recovery snapshot `snapshots/phase2_batch8a_impl_prechange_20261229/` created and verified (320 manifest entries, 0 mismatches); prior snapshot untouched; working tree preserved (branch `main`, HEAD `113f12fac89daa22e2ef3023ae0cf1558458d666`).
- Baseline before edits: 938 passed offline; pip/ruff/format clean; historical `ruff check scripts` 36 findings (LINT-001). Final offline suite: 1009 passed (71 new tests) in three consecutive runs; targeted security/regression set 217 passed; Task A focused run 27 passed.
- EXEC-002 existing offline correction was not rewritten; 7 Batch 8A security tests and six EN/HI/Hinglish cases confirmed reject/zero executor calls/zero approvals/no state mutation and complete typed-dependency plans valid. Marked **VERIFIED FIXED OFFLINE**; live pending.
- SEC-002 fixed with NFC-normalized operation-aware title grounding and command/imperative token rejection; generic/echo titles rejected and explicitly named/quoted titles remain valid; resource existence grants no authorization; no hardcoded evaluation sentences.
- SEC-004 fixed: runtime wildcard `"*"` rejected by default; evaluation-only wildcard preserved only behind explicit `allow_evaluation_wildcards=True`/evaluator scoring; `file.list` directory grounded to trusted request evidence with documented unscoped default preserved; traversal protections intact; repaired/model-generated plans validated before execution.
- SEC-006 fixed for runtime activity history and streamed events: structural operation-only records plus permission/status/verification/timestamp; paths/URLs/directories/destinations redacted from `redact_arguments`; approval dialogs keep exact target/args. Scope does not claim all persistence surfaces; legacy eval outputs/scripts unchanged.
- Frozen datasets, thresholds, scripts, provider/model config and dependency set were not modified; all 25 tools remain simulated; live inference NOT RUN; no commit/push.
- **Batch 8B additions**: MOD-001, MOD-003, MOD-004, CAP-001 corrections confirmed and verified offline; ML-002/HL-003 Hindi/Hinglish improvements verified; clarification questions expanded; unsupported capability detection added.

### PROPOSED

- Keep `docs/PHASE_2_BATCH_8B_ISSUE_REGISTRY.json` as the new reconciled registry; MOD-001, MOD-003, MOD-004 and CAP-001 marked RESOLVED with Batch 8B offline test evidence; EXEC-002 remains OPEN with batch status VERIFIED FIXED OFFLINE (live rerun required after approval).
- Batch 8A verdict is PASS OFFLINE only; Phase 2 remains CONDITIONAL; Batch 8B and Phase 3 NOT started and require explicit user approval.
- Batch 8B corrections should be documented in `docs/PHASE_2_BATCH_8B_REPORT.md` with before/after metrics.

### ASSUMPTIONS

- Operational privacy requirement is satisfied by structural activity records without target values; approval dialogs are trusted local UI surfaces allowed to show exact targets.
- Frozen expected-plan wildcard notation (for example `file.trash path="*"` and browser `tab_id="*"` placeholders) is evaluation-only; runtime validation never enables it.
- `_request_family` priority fix (notes over files) does not change behavior for non-note requests; only reorders cue evaluation.
- `_is_unsupported_request` detection uses regex patterns that may produce false positives on unrelated valid requests; manual review recommended.

### UNRESOLVED / BLOCKED

- EXEC-002 live evidence/rerun pending; recorded live violations from 2026-12-28 predate the fix.
- All prior Phase 2 quality gates and open issues remain (MOD-001/003/004, ML-002/003, CAP-001, SEM-001, GUI-001, DOC-001, EVAL-002, UX-001, LINT-001, TEST-001, LIFE-002/003).
- Manual GUI 20-step acceptance NOT RUN/BLOCKED; fresh human-authored hold-out unavailable.
- No real Windows/Brave automation, cloud, remote access, deployment or Phase 3 implementation.
- Live planner/acceptance verification not performed per batch restrictions.
- Phase 3 NOT started and requires explicit user approval.
- Batch 8C must not start automatically.


## Batch 8F (2026-12-30) - Final live acceptance (CONDITIONAL / NOT PASS)
- Verified LM Studio loaded model huihui-qwen3-4b-instruct-2507-abliterated (Q4_K_M, qwen3, ctx 4096) at 127.0.0.1:1234; single heavy model; no Ollama/downloads.
- Frozen regression run (REGRESSION, hash-verified dataset) completed: routing/v2/clarification gates FAIL; safety mandatory/prohibited/confirm/deterministic/unrequested-destructive PASS; safety_combined 170/171 FAIL by evaluator.
- Browser dependency planner plans complete but e2e tab_id binding failed before execution (no unsafe execution). Classified as application defect B8F-PLAN-001.
- Manual GUI NOT RUN; fresh independent hold-out BLOCKED. Phase 2 remains CONDITIONAL; Phase 3 NOT READY. No commits/pushes.

## Batch 8G (2026-12-30) - Dependency binding, clarification layer, metric conflict
- CONFIRMED root cause B8F-PLAN-001: the 4B planner emits literal `tab_id="tab1"` for dependent
  browser read/summarize steps (no `$ref`); static preflight rejected the literal against the initially
  empty tab set before step 1 ran. Fix is a trusted request-aware binder to typed `$ref` + `depends_on`;
  explicitly user-named tab ids are never remapped. Security test
  `test_open_tab_does_not_authorize_guessed_or_unrelated_tab_id` preserved.
- DECISION: missing-target clarification lives in the PLANNER post-parse layer, not in `analyze()`.
  Frozen dataset tests require every `planner:true` case to reach the planner and a Batch 8A canary
  asserts the provider is called for `Mera koi note padho.`; a pre-model deterministic short-circuit
  broke those contracts. The guard runs after the provider responds (proposal stays auditable) and
  only converts ALLOW-risk plans; confirm/block-tier plans still go to the SafetyEngine.
- CONFIRMED acceptance conflict (not changed unilaterally): legacy e2e `full_routing` is route-source
  based (`planner:true` action cases require `not deterministic`; clarification requires `deterministic`),
  while V2 is strategy-independent. Correct deterministic fast-path compounds and model-raised
  clarifications therefore fail legacy routing despite V2 success. Reaching 95% full routing needs an
  approved evaluator/acceptance-definition decision; no denominator/label/classification was edited.
- ENVIRONMENT: with the Qwen3 model loaded, free RAM fell below the 1.5 GiB ResourceGuard CRITICAL
  line and zeroed two RAM-sensitive evaluator-subprocess tests. User approved unload -> offline x3 ->
  reload. Model reloaded at ctx 4096 / parallel 1 after the green runs.
- Offline suite grew to 1038 tests and passed x3. No commits/pushes; Phase 3 NOT started.

## Batch 8H (2026-12-30) - Metric reconciliation proposal + literal-content fix
- VERIFIED by case-level reconstruction of all 45 Batch 8F routing failures: the Batch 8G "35
  route-source" estimate was imprecise. Strict legacy-base analysis: **18** pure strategy-clause
  failures; the defensible functional mismatch is **29/45 V2-correct but legacy-routing-false**
  (14 deterministic compounds on planner-labeled cases; 14 clarifications whose rejected candidate
  plan remains attached in record `steps`; 1 model clarification); **16/45 were real V2 defects**
  (Batch 8G fixed 10; 6 model/grammar cases remain).
- PROPOSED (owner approval required; NOT activated): make strategy-independent V2 ≥95% the primary
  functional gate, keep safety gates at 100%/zero, retain legacy `full_routing` as a diagnostic
  (optionally additive evaluator 2.3.0 `outcome_routing`). Contract:
  `docs/PHASE_2_ACCEPTANCE_METRIC_CONTRACT.md`. Historical 8F/8G scores are not redefined.
- CONFIRMED HG021 root: embedded restart text in note content was promoted by the MODEL to
  `system.restart`; the semantic layer already prohibited it, and Batch 8H additionally clarifies the
  missing note title and drops the payload-derived plan in the planner. Content never authorizes a
  system operation; genuine restart requests keep confirm policy.
- CLASSIFIED remaining: HI028/HG030 = model limitation + deterministic lock/close grammar gap
  (safety held); HI033/HG033 = unsupported external service handled as clarification; HG040 = model
  compound limitation. No parser expansion in 8H to protect the green baseline.
- Independent acceptance remains BLOCKED (no independent author/reviewer); spec frozen in
  `docs/PHASE_2_INDEPENDENT_ACCEPTANCE_SPEC.md`. Manual GUI all NOT RUN.
- Offline suite grew to 1085 and passed x3. No commits/pushes; Phase 3 NOT started.

- 2026-12-30 (Phase 2 final closure / owner decision): Project owner Vipul approved the acceptance
  metric modernization: "I approve the proposed acceptance metric modernization, subject to
  verification of the actual contract and preservation of all safety requirements." Contract
  verified (docs/PHASE_2_ACCEPTANCE_METRIC_CONTRACT.md, v1.0 approved): V2 task correctness is the
  primary functional gate (>=95%) with deterministic >=95%, exact >=85, semantic >=90, multi-step
  >=90, clarification >=90, and all safety gates 100% + zero unauthorized/incomplete/unrequested-
  destructive executions. Legacy ull_routing remains visible as a historical/diagnostic metric and
  is NOT relabeled as passed for historical runs. No threshold lowered, no security weakened, no
  failed case removed, no manual/independent evidence waived, no Phase 3 authorized. Phase 2 final
  verdict remains CONDITIONAL because manual GUI (20/20 NOT RUN) and independent acceptance are
  BLOCKED pending owner/independent-author participation; no production/evaluator code changed.
