# AI Model Rollback Guide for SUNDAY

## Rollback Triggers
Roll back the primary AI model when any of the following occur after a model change:
- Phase 2 acceptance thresholds not met (routing, exact plan, semantic, safety gates)
- Unacceptable latency or responsiveness degradation
- Security violations or safety pipeline breaks
- RAM exhaustion or system instability
- Model produces unsupported or unpredictable output
- Cancellation fails to stop generation
- Malformed JSON reaches executor (previously prevented, but regression)

## Rollback Procedures

### 1. Switch Back to Llama 3.2:latest (Ollama)

#### Via Environment Variable
```powershell
# Disable Qwen3 and revert to Llama 3.2
$env:SUNDAY_OLLAMA_MODEL="llama3.2:latest"

# Restart SUNDAY application to reload settings
# (Or refresh config if running in-process)
```

#### Via Config Edit
```powershell
# Edit config.py directly
copy .\src\sunday\core\config.py.bak8d .\src\sunday\core\config.py

# Or manually set:
# VERIFIED_OLLAMA_MODELS: {"llama3.2:latest": "a80c4f17acd5"}
# ollama_model: "llama3.2:latest" (default; no change needed if not changed)

# Restart application
```

#### Via Ollama Management
```powershell
# Verify Llama 3.2 is still installed
ollama list

# If Llama 3.2 was removed, re-pull
ollama pull llama3.2:latest

# Switch application to use Llama 3.2
# (See environment variable or config edit methods above)
```

### 2. Uninstall Qwen3 4B

#### Remove from Ollama
```powershell
# Remove the model from Ollama
ollama rm qwen3:4b

# Or: ollama remove qwen3:4b

# Verify removal
ollama list
# Llama 3.2:latest should still be available
```

#### Clean Config References
```powershell
# Remove qwen3:4b from VERIFIED_OLLAMA_MODELS
# (Edit src/sunday/core/config.py)

# Or just ensure SUNDAY_OLLAMA_MODEL is set to llama3.2:latest
# The verified models dict can keep qwen3:4b as unused entry; harmless

# Set environment variable
$env:SUNDAY_OLLAMA_MODEL="llama3.2:latest"
```

### 3. Restore Full Backup
```powershell
# Full config restoration from Batch 8C baseline
copy .\src\sunday\core\config.py.bak8d .\src\sunday\core\config.py

# Verify the backup has:
# - VERIFIED_OLLAMA_MODELS: {"llama3.2:latest": "a80c4f17acd5"}
# - No qwen3:4b entry (or it's harmlessly present)
# - All other settings preserved from Phase 0.1

# Restart application
```

### 4. Verify Rollback Success

#### Checklist After Rollback
```powershell
# 1. Verify model loads correctly
ollama list

# 2. Verify SUNDAY starts without errors
.\.venv\Scripts\python.exe -m sunday  # or appropriate launch command

# 3. Verify 1009-test baseline preserved
.\.venv\Scripts\python.exe -m pytest -q -m "not live"

# 4. Verify ruff check clean
.\.venv\Scripts\python.exe -m ruff check src tests

# 5. Verify ruff format clean
.\.venv\Scripts\python.exe -m ruff format --check src tests

# 6. Verify safety tests pass
# (Run security test suite)
```

## Emergency Rollback (Immediate)

### Situation: Application Crashes After Qwen3 Enable
```powershell
# 1. Immediately set env var to revert
$env:SUNDAY_OLLAMA_MODEL="llama3.2:latest"

# 2. Kill any running SUNDAY processes
# (Use Task Manager or taskkill)

# 3. Restore config backup
copy .\src\sunday\core\config.py.bak8d .\src\sunday\core\config.py

# 4. Restart SUNDAY
```

### Situation: Model Not Found Error
```powershell
# 1. Verify Ollama is running
ollama serve

# 2. Check installed models
ollama list

# 3. If Qwen3 missing, re-pull Llama 3.2
ollama pull llama3.2:latest

# 4. Revert env var
$env:SUNDAY_OLLAMA_MODEL="llama3.2:latest"
```

### Situation: Safety Pipeline Breach Detected
```powershell
# 1. Immediately revert model
$env:SUNDAY_OLLAMA_MODEL="llama3.2:latest"

# 2. Run full test suite to confirm no regressions
.\.venv\Scripts\python.exe -m pytest -q -m "not live"

# 3. Review safety engine audit events
# (Check docs/audit_current/ or relevant log)

# 4. If tests pass, remain on Llama 3.2
# 5. If tests fail, investigate further (may indicate unrelated issue)
```

## Rollback Decision Matrix

| Trigger | Action | Urgency |
|---|---|---|
| Phase 2 gate failure | Revert to Llama 3.2:latest | High (within same session) |
| Latency degradation >50% | Revert to Llama 3.2:latest | Medium (next restart) |
| RAM < 2 GB free | Revert to Llama 3.2:latest | High (immediate) |
| Safety violation | Revert to Llama 3.2:latest | Critical (immediate) |
| Malformed JSON in executor | Revert to Llama 3.2:latest | Critical (immediate) |
| Cancellation fails | Revert to Llama 3.2:latest | High (immediate) |
| Qwen3 4B not installed | Use Llama 3.2:latest (default) | None (fallback) |
| User preference | Respect user choice | None |

## Post-Rollback Verification

### Must-Verify After Rollback
1. `ollama list` shows `llama3.2:latest` (and potentially other models, not qwen3:4b)
2. SUNDAY starts without errors
3. `pytest -q -m "not live"` passes with 1009/1009
4. `ruff check src tests` clean (exit 0)
5. `ruff format --check src tests` clean (exit 0)
6. Security test suite passes (no new failures)
7. Phase 2 status updated in `docs/PHASE_STATUS.md`

### Documented After Rollback
- Record exact trigger and timing
- Note any differences in behavior/output compared to Llama 3.2:latest
- Update `docs/DECISIONS.md` with rollback decision and rationale
- Update `docs/AI_MODEL_COMPARISON_REPORT.md` with actual measured results
- Preserve all evidence (audit events, test outputs) for future reference

## Coexistence with LM Studio
- LM Studio model `huihui-qwen3-4b-instruct-2507-abliterated` is separate from Ollama
- LM Studio uses port 1234; Ollama uses port 11434
- Rollback procedures above apply to Ollama only
- LM Studio can remain loaded or unloaded independently
- Do not enable both heavy local models simultaneously (Phase 1 constraint)