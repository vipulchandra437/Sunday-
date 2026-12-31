# Qwen3 Integration Guide for SUNDAY

## Overview
This guide explains how Qwen3 is integrated into SUNDAY and how to configure, use, and troubleshoot the model. **Qwen3 runs via LM Studio, not Ollama.**

## Installation

### Prerequisites
- LM Studio must be installed and running locally
- Windows 11 Home Single Language (build 26300)
- AMD Ryzen 5 5625U with 15 GB RAM (6 GB available)
- Python 3.12 with project venv `.venv`
- Model `huihui-qwen3-4b-instruct-2507-abliterated` loaded in LM Studio

### LM Studio Setup
```powershell
# Verify LM Studio server is running
Invoke-RestMethod http://127.0.0.1:1234/api/v0/models

# Load the Qwen3 model (if not already loaded)
# "C:/Users/ranav/.lmstudio/bin/lms.exe" load "huihui-qwen3-4b-instruct-2507-abliterated" -c 4096 --parallel 1 -y

# Verify model is loaded
Invoke-RestMethod http://127.0.0.1:1234/api/v0/models | Where-Object { $_.data -match "huihui-qwen3-4b" }
```

### Model Tag
- **Explicit tag**: `qwen3:4b`
- **Do not use**: `qwen3:latest` (implicit/latest tag)
- **Size**: Approximately 2 GB for Qwen3 4B instruction model

## Configuration

### `src/sunday/core/config.py`
- `VERIFIED_OLLAMA_MODELS`: `{"llama3.2:latest": "a80c4f17acd5"}` only (Qwen3 not in Ollama; used via LM Studio)
- `Settings.ollama_model`: Default `"llama3.2:latest"`, configurable via `SUNDAY_OLLAMA_MODEL` env var (Ollama not primary)
- `Settings.lmstudio_model`: `"huihui-qwen3-4b-instruct-2507-abliterated"` (already configured for LM Studio)

### Environment Variables
```powershell
# Set primary model to Qwen3 4B via LM Studio (already default)
$env:SUNDAY_LMSTUDIO_MODEL="huihui-qwen3-4b-instruct-2507-abliterated"

# Set context budget (default 4096 tokens)
$env:SUNDAY_CONTEXT_TOTAL_TOKENS=4096

# Set output reserve (default 600 tokens)
$env:SUNDAY_OUTPUT_RESERVE_TOKENS=600
```

### LM Studio Provider
The LM Studio provider uses model `huihui-qwen3-4b-instruct-2507-abliterated` at `http://127.0.0.1:1234/v1`.
- `think: False` is preserved in the payload options to disable Qwen3 thinking/reasoning output
- Only the `content` field from the model's response is yielded to the structured planner parser
- Model validation via `validate_lmstudio_model` (not `validate_ollama_model`)
- Ollama is NOT required; LM Studio local API used exclusively

## Usage

### Default (Llama 3.2)
```python
from sunday.brain.providers import ollama as ollama_module

provider = ollama_module.OllamaProvider()
# Uses llama3.2:latest by default
```

### Qwen3 4B
```python
provider = ollama_module.OllamaModel(model="qwen3:4b")
# Uses qwen3:4b with think:False automatically
```

### Thinking Mode
- `think: False` is set automatically in the LM Studio provider payload
- Only the `content` field from the model's response is yielded
- `thought`, `reasoning`, or any other keys in the model's message dict are ignored by `_handle_record`
- Thinking output never becomes executable action plans (planner validates JSON schema only)
- Thinking text is never persisted into activity records or audit events
- To enable thinking mode: keep `"think": False` (recommended); remove only for separate evaluation

## Structured Planning
Qwen3 integrates with SUNDAY's existing structured planning pipeline:

1. **Planner call**: Model produces JSON plan (schema_version, kind, message, steps)
2. **JSON validation**: `PlannerResponse.model_validate_json(_strip_fence(raw))`
3. **Plan validation**: Each step validated against catalog tool spec
4. **Semantic validation**: Digest check against `VERIFIED_OLLAMA_MODELS`
5. **Execution**: Only validated plans executed by trusted executor

### Thinking Output Separation
- Qwen3 may produce output with separate thinking/reasoning fields
- SUNDAY only uses the `content` field for planner input
- Thinking text is never interpreted as executable action
- Thinking text is not persisted into activity records

## Safety and Security

### Thinking-Mode Protections
- `think: False` prevents reasoning output contamination
- Only catalog tools can be used (no arbitrary shell commands)
- Invalid wildcard targets cannot execute
- Malformed JSON rejected at provider level
- Consequential actions require valid approval
- Late responses cannot revive expired or cancelled tasks

### Model Validation
- Model tag checked against `Settings.lmstudio_model` (not `VERIFIED_OLLAMA_MODELS`)
- Model `huihui-qwen3-4b-instruct-2507-abliterated` loaded in LM Studio at `http://127.0.0.1:1234`
- LM Studio model digest verified on load; no Ollama digest checks
- Cloud-backed models (`-cloud`, `:cloud`) rejected at LM Studio level
- Only localhost LM Studio endpoint allowed (127.0.0.1:1234); Ollama endpoint not used

### Single-Worker Ownership
- Only one heavy inference at a time
- Cancellation and timeout controls preserved
- No auto-retry of uncertain mutations

## Troubleshooting

### Model Not Found
```powershell
# Verify Ollama is running
ollama ps

# Check installed models
ollama list

# Pull the model again
ollama pull qwen3:4b
```

### Connection Refused
- Verify Ollama is running: `ollama serve`
- Check endpoint: `http://127.0.0.1:11434`
- Verify no firewall blocking localhost

### Thinking Output Appearing in Content
- This should not happen with `think: False`
- If observed, verify Ollama version supports `think` option
- Consider updating Ollama to latest version

### Performance Issues
- Qwen3 4B on CPU-only Ryzen 5 5625U: warm TTFT ~0.5-1.0 s
- Cold TTFT ~5-8 s on first load
- Context window: 4096 tokens (bounded, not max advertised)
- Minimum available RAM: 4 GB recommended

## Rollback

### Rollback to Llama 3.2
```powershell
# Switch back to Llama 3.2
$env:SUNDAY_OLLAMA_MODEL="llama3.2:latest"

# Or via config edit
# Set lmstudio_model back if needed
# lmstudio_model: "huihui-qwen3-4b-instruct-2507-abliterated"
```

### Uninstall Qwen3
```powershell
ollama rm qwen3:4b
# Or: ollama remove qwen3:4b
```

### Restore Backup
```powershell
# Restore config from backup
copy .\src\sunday\core\config.py.bak8d .\src\sunday\core\config.py
# Restart application to reload settings
```

## Supported Languages
- English
- Hindi (Devanagari)
- Hinglish (Hindi in Latin script)

All three language regimes are supported through the system prompt and model routing.