# SUNDAY Decisions and Open Questions

Last updated: 2026-12-20 (Phase 0).

Legend: **Confirmed** = stated by the user. **Proposed** = recommended by Phase 0,
awaiting the user's approval where it costs something or changes behaviour.
**Accepted** = already true in the environment and being reused.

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
