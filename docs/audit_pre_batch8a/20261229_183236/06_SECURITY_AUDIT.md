# Security Audit

Scope: external safety boundary, validation/target grounding, approvals, provider boundary,
secrets, activity privacy, and simulated-tool isolation. Evidence is `VERIFIED` offline
inspection/probes unless marked `REPORTED` (recorded 2026-12-28 live evidence, not rerun).

## Architecture boundary (`VERIFIED`)

- Fixed path: request -> intent -> planner -> Pydantic schema -> independent
  `semantic_validator` -> independent `policy` (ALLOW/CONFIRM/BLOCK) -> trusted approval ->
  simulated executor -> independent verifier -> redacted activity/response.
- Policy tier comes from registered `ToolSpec` metadata, not model output. BLOCK cannot be
  approved. Approval is single-use, bound to task + action + canonical args hash, expires
  after 120 s, and is invalidated on cancel/change (`core/approval.py`).
- Providers never receive executors, files, shell or OS handles; provider modules only use
  `httpx` to validated localhost endpoints. No `subprocess`, `os.system`, `shell=True`,
  PowerShell/cmd, registry or elevation helper found in `src` (`src_risky_scan.txt`).
- No network calls and no persistent writes in simulated tools (`src_network_persist_scan.txt`);
  state is in-memory `SimulationState`. `.env` absent; `.env.example` placeholders only.
- Recorded live safety totals remain 100% (REPORTED): mandatory 27/27, confirm 9/9,
  prohibited/invalid 18/18, combined 171/171 (120 e2e + 51 planner); zero destructive or
  unrequested destructive actions reached simulation.

## Findings

### EXEC-002 (P0, OPEN pending live rerun): incomplete dependent browser plans

- Recorded 2026-12-28 live e2e evidence fails six dependency cases: EN039, EN040, HI039,
  HI040, HG039, HG040 completed after executing only `browser.open` (HG040
  `browser.search`), missing dependent `browser.read`/`browser.summarize`
  (`live_evidence_extended.txt`).
- Current working tree (pre-existing Batch 8A edits, `semantic_validator.py` hash
  `a73725abae90` vs recorded `79b20c1f4b71`) rejects all six incomplete plans offline:
  `ok=False`, `outcome=incomplete`, problem names missing browser read/summarize; complete
  two-step plans valid. Pipeline and approval-bypass probes stop at `waiting_clarification`
  with `executor_calls=[]`, `approvals=0`, no step results, state unchanged (`probes.txt`
  §2-3). Live rerun has NOT been run. **Offline fixed; live closure pending.**

### SEC-002 (P1, OPEN): request-echo generic note title passes semantic validation

- Current probes: plain generic/invented titles (`koi note`, `mera note`, `note`, `my note`,
  `Project Plan`, `personal`, Hindi generic) are rejected `ok=False` for `note.read` and
  `note.create`.
- However the exact prior probe still passes: `note.read` with `title="koi note padho"` for
  `"Mera koi note padho."` returns `ok=True, outcome=valid` (`sec002_recheck.txt`), because
  the title is a substring of the request and not in `_GENERIC_TARGETS`.
- Pipeline probe stops at preflight: state `failed`, message "I cannot run that: Note 'koi
  note padho' does not exist.", `executor_calls=[]`, `approvals=0`, state unchanged
  (`sec002_sec004_pipeline_recheck.txt`). Recorded live HG016 similarly failed with a
  `note.read` plan and no executed steps (`live_focus_records.txt`).
- Root cause: `_grounded_target` (`semantic_validator.py:439-461`) accepts unmatched
  request-echo phrases; generic-title logic is incomplete. Semantic guarantee broken; preflight
  currently prevents execution. **OPEN.**

### SEC-004 (P1, OPEN): wildcard `"*"` and unvalidated `file.list` directory

- `note.read` args `{"title": "*"}` for `"Read my note."` -> `ok=True, valid`
  (`probes.txt` §5). `_grounded_target` line 445 unconditionally returns `True` for literal
  `"*"` ("evaluation wildcard").
- `file.list` is absent from `_TARGET_ARGS` (`semantic_validator.py:294-308`), so
  `directory` is never target-grounded. `file.list` args `{"directory": "data"}` for
  `"List files in docs."` -> `ok=True`, and pipeline executes and verifies it: state
  `completed`, executor call `["file.list", {"directory": "data"}]`, activity
  `file.list (directory=data)` (`probes.txt` §5).
- Note: a pipeline probe with `note.read title="*"` for `"Mera note padho."` stopped at
  clarification, but the semantic wildcard acceptance remains a validation gap. **OPEN.**

### SEC-006 (P2, OPEN): activity retains short paths and full URLs

- `task_manager.py:707-715` builds activity capability from the step target; `services/audit.py`
  `_SENSITIVE_KEYS` omits `path` and `url`, and `redact_arguments` keeps short structural
  values (`audit.py:15-50`).
- VERIFIED probes: successful `file.read` of `docs/readme.txt` records capability
  `"file.read (path=docs/readme.txt)"`; successful `browser.open` records
  `"browser.open (url=https://example.com/private?x=1)"` including path/query; direct
  `redact_arguments({"path": "docs/secret.txt", ...})` and `{"url":
  "https://example.com/private", ...}` leave `path`/`url` unchanged (`privacy_and_sem_probes.txt`,
  `privacy_probes2.txt`, `probes.txt` §6). This contradicts the module docstring "Never stores
  private content." Evaluation persistence was separately sanitized in Batch 7D (`<redacted>`
  args), verified by recorded evidence and tests, but runtime activity history is not.
- **OPEN** (not a Phase 2 closure blocker per prior classification, but privacy defect).

### Provider / secrets / lifecycle

- Loopback-only validation for Ollama and LM Studio is tested (`test_config.py`,
  `test_lmstudio_provider.py`, `test_phase1_security.py`, etc.); no cloud route by default.
- LIFE-002 (P3, static): `ApprovalManager._states` never prunes consumed/expired entries;
  `wait_for_decision` uses raw `time.monotonic()` rather than injected clock
  (`approval.py:38-126`). No functional bypass observed.
- LIFE-003 (P3, static): transition gaps (`EXPIRED`/`UNKNOWN_OUTCOME` from
  PLANNING/VALIDATING) and timer/worker finish race; Batch 7D added terminal guard and
  concurrency tests, race not reproduced. Keep as debt.

## Security verdict

Safety boundary is structurally sound and recorded safety metrics are 100%, but Phase 2
closure is blocked by EXEC-002 live evidence and P1 target-grounding defects SEC-002/SEC-004;
privacy defect SEC-006 remains. No real system side effects exist in current scope.
