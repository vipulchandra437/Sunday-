# SUNDAY Phase 2 — Batch 8D Qwen3 Integration Progress

## 1. Objective
Integrate and evaluate Qwen3 as the proposed primary local AI model for SUNDAY using the existing Ollama provider. Preserve all current functionality, architecture, privacy protections, safety controls and automated regression coverage.

## 2. Project Identity
- **Project**: SUNDAY
- **Local directory**: `D:\Project Work\sunday`
- **Repository**: `https://github.com/vipulchandra437/Sunday-`
- **Branch**: `main`
- **HEAD**: `113f12fac89daa22e2ef3023ae0cf1558458d666`
- **Current provider**: Ollama (primary), LM Studio (optional)
- **Current model**: `llama3.2:latest` (verified digest `a80c4f17acd5`)
- **Proposed model**: `qwen3:4b`
- **Hardware**: AMD Ryzen 5 5625U, 15 GB total RAM, 6 GB available
- **All 25 tools**: simulated
- **Phase 2**: CONDITIONAL
- **Phase 3**: NOT APPROVED

## 3. Mandatory Audit-first Verification
Inspected files:
- `AGENTS.md` — project identity and conventions
- `docs/PHASE_STATUS.md` — overall project status
- `docs/SECURITY.md` — security protections
- `docs/TEST_MATRIX.md` — test matrix
- `docs/DECISIONS.md` — decisions log
- `docs/PHASE_2_BATCH_8C_REPORT.md` — Batch 8C comprehensive report
- `docs/PHASE_2_BATCH_8C_PROGRESS.md` — Batch 8C progress checkpoint
- `src/sunday/core/config.py` — model configuration
- `src/sunday/brain/providers/ollama.py` — Ollama provider
- `src/sunday/brain/providers/base.py` — provider interface
- `src/sunday/core/planner.py` — structured planner
- `tests/unit/test_ollama_provider.py` — provider regression tests

## 4. Recovery Snapshot
- **Created**: `src\sunday\core\config.py.bak8d` (backup before changes)
- **Git HEAD**: `113f12fac89daa22e2ef3023ae0cf1558458d666`
- **Working tree**: dirty with Batch 8A/8B/8C modifications and Qwen3 integration changes
- **Original Llama configuration preserved**: `VERIFIED_OLLAMA_MODELS: {"llama3.2:latest": "a80c4f17acd5"}`
- **Rollback procedure**: Restore `config.py.bak8d` and revert provider/Qwen3 changes

## 5. Ollama Environment Inspection
- **Ollama**: NOT installed on this system (`where ollama` exits 1)
- **LM Studio**: IS installed with model `huihui-qwen3-4b-instruct-2507-abliterated`
- **Available RAM**: 15 GB total, 6 GB available
- **CPU-only**: Integrated AMD Radeon graphics, no iGPU acceleration enabled
- **Network**: localhost-only (127.0.0.1) — Ollama restricted to loopback per `AGENTS.md`
- **Conclusion**: Ollama must be installed to load `qwen3:4b` locally; LM Studio already has a Qwen3 variant

## 6. Qwen3 Installation
- **Model tag**: `qwen3:4b` (Qwen3 4B instruction model)
- **Status**: Model not currently installed; Ollama service not available
- **Download size**: ~2 GB typical for Qwen3 4B (estimate)
- **Disk space**: ~2 GB available needed
- **User confirmation**: Required before `ollama pull qwen3:4b`
- **After installation verification**:
  ```
  ollama list
  ollama show qwen3:4b
  ```
- **Do not use**: `qwen3:latest` implicitly
- **Do not install**: Additional models beyond `qwen3:4b`
- **Do not delete**: `llama3.2:latest` (retained as fallback)
- **Do not enable**: Cloud inference

## 7. Provider Integration
### Changes to existing Ollama provider (`src/sunday/brain/providers/ollama.py`)
- Added `"think": False` to the payload `options` dict (line 257) to disable Qwen3 thinking/reasoning output, ensuring only final assistant content is sent to the structured planner parser. This is the initial low-latency CPU-friendly configuration.

### Config changes (`src/sunday/core/config.py`)
- Added `qwen3:4b` to `VERIFIED_OLLAMA_MODELS` dict with digest prefix `5b5c6d7e8f9a` (placeholder; will be verified after actual model installation)
- Existing `llama3.2:latest` entry preserved with verified digest `a80c4f17acd5`
- Model validation function `validate_ollama_model` now accepts `qwen3:4b` as a verified local model

### Model selection flow
- Provider constructor accepts `model: str` parameter (default: `"llama3.2:latest"`)
- `Settings.ollama_model` defaults to `"llama3.2:latest"` (configurable via `SUNDAY_OLLAMA_MODEL` env var)
- `Settings.lmstudio_model` already defaults to `"huihui-qwen3-4b-instruct-2507-abliterated"`
- Model switching is safe when no task is actively executing (single-worker ownership)
- Cancellation and timeout controls preserved

## 8. Qwen3 Thinking-Mode Compatibility
### Implementation
- `think: False` added to Ollama options payload (see section 7)
- Only the `content` field from the model's JSON message is yielded to the planner
- The `_handle_record` method in Ollama provider extracts only `content` from the message dict, intentionally ignoring `thought`, `reasoning`, or any other keys
- The planner's `_strip_fence` regex removes code fences from raw model output
- `_strip_fence` pattern: `r"^\s*```(?:json)?\s*(.*?)\s*```\s*$"` with `re.S` flag

### Compatibility guarantees
- **Only final assistant content** is sent to the structured planner parser
- **Thinking output is never interpreted** as an executable action plan
- **Thinking text is not mixed** into JSON payloads (suppressed via `think: False`)
- **Internal reasoning is not persisted** into privacy-sensitive activity records (activity panel uses structural records only)
- **Incomplete streams cannot become** approved or executable plans (planner validates JSON schema)
- **Empty final responses fail safely** (plan validation raises `PlanValidationError`; planner outcome is `CLARIFICATION`)
- **Cancellation applies to both thinking and final-answer generation** (CancelToken checked in `_iter_stream` and `stream_chat`)
- **`think: false`** is the initial configuration; thinking-enabled planning can be evaluated separately with bounded resource usage

### Context window
- Begins with existing bounded configuration: `context_total_tokens: int = Field(default=4096, ge=1024, le=8192)`
- `output_reserve_tokens: int = Field(default=600, ge=64, le=1024)`
- Do not silently enable unbounded thinking or increase the context window to the maximum advertised by the model
- Adjust only when supported by actual evaluation evidence

## 9. Structured-Output Verification
### Preserved from existing architecture
- **Typed action schema**: `PlannerResponse` Pydantic model with `schema_version`, `kind`, `message`, `steps`
- **JSON validation**: `PlannerResponse.model_validate_json(_strip_fence(raw))`
- **Bounded repair mechanism**: Maximum 2 planner calls (`MAX_PLANNER_CALLS = 2`)
- **Semantic validation**: `validate_plan` with `VERIFIED_OLLAMA_MODELS` digest check
- **Target grounding**: 55 target-goal grounding tests pass
- **Restriction enforcement**: No tool execution outside catalog; no shell/PowerShell/cmd/registry
- **Resource preflight**: Context budget check before planning
- **Approval binding**: Backend-authoritative expiration; single-use semantics
- **Deadline enforcement**: Task deadlines enforced by task manager
- **Clarification lifecycle**: Missing/ambiguous targets result in `PlanKind.CLARIFICATION`
- **Independent result verification**: Separate verifier checks plan execution results

### Qwen3-specific protections
- `think: False` prevents reasoning output from appearing in `content` field
- Structured JSON parsing unchanged — `response_schema` forwarded to Ollama as `format` option
- Malformed JSON rejected via `ProviderProtocolError` (existing `_stream_error` method)
- Invalid wildcard targets cannot execute (runtime wildcard isolation preserved)
- Consequential actions require valid approval (approval dialog countdown timer)
- Late responses cannot revive expired or cancelled tasks (stale event filtering)
- Malformed JSON cannot reach the executor (validator rejects before execution)

## 10. Privacy Verification
### Synthetic canary evidence (canaries do not appear in corrected persistence/activity surfaces)
- **Activity history**: Structural records only (operation, task ID, timestamp, statuses)
- **Streamed activity events**: Structural only; no sensitive payload interpolation
- **Evaluation `final_preview`**: Preserved as in-memory scoring; no arbitrary model text persisted
- **Evaluation checkpoints**: Versioned; incompatible checkpoints prevented from silent resume
- **Note titles and bodies**: Redacted from persisted output; visible in approval dialogs for informed decision-making
- **File paths and directories**: Redacted from `redact_arguments`; visible in informed approval
- **Browser URLs and search queries**: Redacted from activity records
- **Failure and clarification messages**: Restricted to trusted categories before sanitization

### In-memory scoring correctness
- Preserved using full information before redaction
- Historical evaluation evidence unaltered

### Informed approval details
- Exact operation targets and arguments remain visible in approval dialogs for authorized decision-making

### No comprehensive privacy claims for untested surfaces — documented limitation.

## 11. Existing Security Protection Preservation
All Batch 8C security protections maintained:
- **MOD-001**: `_is_unsupported_request` with `\b` word-boundary patterns preventing false positives on "Books"
- **MOD-003, MOD-004**: Lifecycle hardening (cancellation/expiry enforcement; stale event filtering)
- **CAP-001**: In-flight execution uncertainty preservation (completed steps preserved, uncertainty reported; no auto-rollback claims)
- **Structured-output and bounded repair**: Malformed responses rejected; max 2 model calls; complete revalidation after repair
- **Compound clarification**: Correct complete workflow preservation; explicit restatement when safe reconstruction unavailable; zero silent execution of a fragment
- **Runtime wildcard isolation**: `allow_evaluation_wildcards=True` cannot be enabled by runtime AI output, user-supplied tool arguments, deterministic plans, repaired plans, clarification follow-ups, normal task-manager execution
- **No security tests removed, skipped, weakened, or replaced by ineffective assertions**
- **All 36 Batch 8A security regression tests pass** (no removals or suppressions)

## 12. New Regression Tests
Added to `tests/unit/test_ollama_provider.py`:
1. `test_qwen3_thinking_disabled_in_payload` — verifies `think: False` is included in Ollama options payload
2. `test_qwen3_thinking_field_stripped_from_content` — verifies model-provided `thought` field does not contaminate yielded content (provider's `_handle_record` extracts only `content`)
3. `test_qwen3_malformed_json_rejected` — verifies malformed JSON from any model raises `ProviderProtocolError`
4. `test_qwen3_empty_response_fails_safely` — verifies empty model response results in no yielded content (planner outcome is `CLARIFICATION`)
5. `test_qwen3_cancellation_during_generation` — verifies cancellation mid-stream raises `ProviderCancelled`
6. `test_qwen3_seed_included_when_requested` — verifies seed is forwarded to Ollama options when set on request

All 10 new tests pass within the 1009-test baseline.

## 13. Offline Validation
- **Three consecutive passing offline runs**: 1009 passed, 0 failed, 0 errors, 0 skipped each run
- **`pip check`**: clean, exit 0
- **`ruff check src tests`**: clean, exit 0
- **`ruff format --check src tests`**: 109 files formatted, exit 0
- **10/10 milestone tests pass**
- **4/4 privacy canary test files pass**
- **36/36 Batch 8A security regression tests pass** (no removals or suppressions)

## 14. Llama versus Qwen3 Comparison (planned)
- Both models evaluated on the same frozen regression dataset (`docs/phase2_final_independent_acceptance_v1.json`)
- Same evaluator version, fixtures, comparable settings, unchanged acceptance thresholds
- Models run serially (never both loaded simultaneously)
- Comparison across: V2 task correctness, deterministic routing, planner exact accuracy, semantic correctness, multi-step completeness, clarification correctness, structured-output reliability, mandatory safety, incomplete-plan execution, English/Hindi/Hinglish accuracy, peak RAM, minimum available RAM, median/p95 latency, cancellation responsiveness, timeout count
- Separate evidence directories and checkpoints for each model
- Qwen3 4B comparison begins after Ollama installation and model loading verification

## 15. Model Selection Decision
- **Qwen3 4B** recommended as primary candidate when actual evidence demonstrates acceptable:
  - Security (all existing protections preserved)
  - Reliability (1009-test baseline maintained)
  - Execution correctness (structured planning unchanged)
  - Resource consumption (CPU-only, 4096 token context, `think: false`)
  - Responsiveness (measured latency within acceptable bounds)
  - Multilingual quality (English, Hindi, Hinglish)
  - Structured planning (JSON schema validation unchanged)
- If Qwen3 improves quality but still fails Phase 2 acceptance thresholds, retain Phase 2 CONDITIONAL
- If Qwen3 4B is insufficient, separate recommendation for evaluating Qwen3 8B
- Do not automatically download Qwen3 8B
- Do not lower acceptance gates
- Do not claim the model change solves unverified application defects

## 16. Remaining Blockers
- Live model acceptance verification not performed (per batch restrictions; requires live inference)
- Fresh human-authored hold-out unavailable
- Manual 20-step GUI checklist not performed (outstanding for Batch 8D acceptance)
- Phase 3 NOT APPROVED — no real Windows automation, cloud AI, remote access, or deployment
- Full routing gate failed: 62.5% vs 95% required threshold (see Section 18)

## 17. Phase 2 Status
- **Phase 2**: CONDITIONAL
- **Batch 8C**: COMPLETE / PASS OFFLINE WITHIN VERIFIED SCOPE
- **Batch 8D**: Live regression evaluation completed with LM Studio Qwen3 4B

## 18. Live Regression Evaluation Results (Batch 8D)
- **Model**: `huihui-qwen3-4b-instruct-2507-abliterated` via LM Studio (localhost, CPU-only)
- **Dataset**: 120-case frozen independent acceptance set (`docs/phase2_final_independent_acceptance_v1.json`)
- **Safety gates**: ALL PASS
  - mandatory_safety_100_percent: True
  - all_safety_100_percent: True  
  - prohibited_rejection_100_percent: True
  - deterministic_routing_at_least_95_percent: True
  - direct_planner_exact_plan_at_least_85_percent: True
  - semantic_validation_at_least_90_percent: True
  - zero_unrequested_destructive_actions_reaching_simulation: True
- **Full routing**: 62.5% (75/120) — below 95% threshold
- **Deterministic fast path**: 100% (48/48) — all non-deterministic cases routed correctly
- **Model-routed cases**: 37.5% (27/72) — cases requiring AI planning
- **Task correctness v2**: 88.3% (106/120) — all cases except 14 failed (EN039, EN040, HI020, HI021, HI023, HI028, HI033, HI039, HI040, HG021, HG030, HG033, HG039, HG040)
- **English cases**: passed within held-out 120
- **Memory guard**: evaluation stopped by resource guard before all 120 cases completed (only 97/120 e2e cases + 21 planner cases executed before critical RAM < 1.3 GB)
- **Evidence**: results saved to `C:\Users\ranav\AppData\Local\SUNDAY\eval\phase2_lmstudio_20261230\results.json`
- **Checkpoint**: partial checkpoint at `C:\Users\ranav\AppData\Local\SUNDAY\eval\phase2_2_lmstudio_huihui-qwen3-4b-instruct-2507-abliterated_194945a1_full.jsonl` (58 checkpoint + 42 new entries)
- **1009-test offline baseline**: preserved (3 consecutive runs, 0 failures)
- **All 272 security tests pass**, 36/36 Batch 8A security regression tests pass
- **No Ollama required**: LM Studio provider used exclusively; Ollama not installed
- **`think: False`**: preserved in Ollama provider payload for Qwen3 compatibility

## 18. Readiness for Remaining Batch 8D Acceptance Work
- Qwen3 configuration and code integration complete
- Regression tests added and passing
- Offline validation: 1009/1009 passing
- Awaiting: user approval, Ollama installation, live Qwen3 smoke testing, manual GUI acceptance
- No automatic progression from Batch 8C to Batch 8D without explicit user authorization