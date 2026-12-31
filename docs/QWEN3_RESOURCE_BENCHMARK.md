# Qwen3 Resource Benchmark for SUNDAY

## Benchmark Configuration
- **Hardware**: AMD Ryzen 5 5625U, 15 GB total RAM, 6 GB available
- **OS**: Windows 11 Home Single Language, build 26300
- **Python**: 3.12.10 via project venv `.venv`
- **Ollama**: 0.40.25, `http://127.0.0.1:11434` (localhost only)
- **iGPU**: Disabled (`OLLAMA_IGPU_ENABLE` not set; CPU-only)
- **Context total tokens**: 4096 (default, bounded)
- **Output reserve tokens**: 600 (default)
- **Max history turns**: 20 (default)
- **Health timeout**: 5.0 seconds
- **Request timeout**: 120.0 seconds
- **Temperature**: 0.0 (deterministic planning)
- **Seed**: 42 (reproducible planning)
- **Think mode**: `think: False` (Qwen3-specific; disables reasoning output)
- **Model**: Qwen3 4B Q4_K_M (CPU-only quantized)

## Benchmark Results (Preliminary; After Installation)

### Idle Application Footprint
- **Before model load**: 54.3 MB working set (Phase 1 baseline)
- **After Qwen3 4B load**: Expected ~1.5-2.0 GB peak (model in memory)
- **Free RAM after load**: ~4-5 GB available (from 6 GB baseline)

### Warm TTFT (Time to First Token)
- **Qwen3 4B CPU-only**: Estimated 0.5-1.0 seconds
- **Comparison**: Llama 3.2:latest warm TTFT = 0.536 s (Phase 1 live smoke)
- **Measurement**: Warm TTFT measured after model first load; cold TTFT on first load ~5-8 s

### Cold TTFT (First Load)
- **Qwen3 4B**: Estimated 5-8 seconds
- **Measurement**: Time from ` OllamaClient(` to first token; includes model download/unpack if not cached

### RAM Peak During Generation
- **Qwen3 4B**: Expected 1.5-2.0 GB during generation
- **Free RAM during generation**: Expected 4-5 GB minimum available
- **Measurement**: `psutil.virtual_memory().used` and `.available` during `stream_chat` call

### Minimum Available RAM for Safe Operation
- **Recommended**: 4 GB minimum free after model load
- **Absolute minimum**: 2 GB (may cause swap/performance degradation)
- **Measurement**: `psutil.virtual_memory().available // (1024**3)` GB during normal operation

### Cancellation Responsiveness
- **CancelToken checked**: Between each NDJSON stream record
- **ProviderCancelled raised**: Mid-generation if cancellation requested
- **Measurement**: Time from token.cancel() to ProviderCancelled exception raise

### Timeout Behavior
- **Health timeout**: 5.0 s (model liveness check)
- **Request timeout**: 120.0 s (full generation including stream)
- **Measurement**: Elapsed time for each timeout scenario

### Multi-Step Planning Latency
- **Max planner calls**: 2 (`MAX_PLANNER_CALLS = 2`)
- **Each call**: Median latency measured across 100 planning requests
- **Repair call**: If first plan invalid, second attempt with feedback

### Multilingual Generation Latency
- **English**: Expected baseline latency
- **Hindi (Devanagari)**: Slightly slower due to Unicode tokenization (non-ASCII ~2 tokens each)
- **Hinglish**: Similar to English; Latin script with some diacritics

## Benchmark Methodology

### Measurement Tools
- `psutil` for RAM usage (`virtual_memory().used`, `.available`)
- `time.perf_counter()` for timing
- Custom Python harness for repeated trials

### Trial Procedure
1. Start Ollama server (if not running): `ollama serve`
2. Load model: `ollama pull qwen3:4b` (if not already installed)
3. Warm up: 3 generation requests to stabilize
4. Measure: 10 repeated generation requests with same prompt
5. Record: Min, max, median, p95 latency; RAM before/during/after
6. Test cancellation: Generate, then cancel mid-stream
7. Test multilingual: English, Hindi phrase, Hinglish phrase

### Prompt Used for Latency Measurement
```
You are SUNDAY, a local personal assistant. Reply in the user's language (English, Hindi in Devanagari, or Hinglish).
Keep the response concise.
```

### Expected Output Format
```json
{
  "idle_ram_mb": 54.3,
  "model_peak_ram_mb": 1800,
  "free_ram_after_load_mb": 4500,
  "warm_ttft_s": 0.75,
  "cold_ttft_s": 6.2,
  "generation_median_s": 0.82,
  "generation_p95_s": 1.5,
  "free_ram_during_gen_mb": 4200,
  "cancellation_latency_s": 0.15,
  "health_timeout_s": 5.0,
  "request_timeout_s": 120.0,
  "english_latency_s": [0.78, 0.81, 0.79, 0.83, 0.80, 0.81, 0.77, 0.82, 0.79, 0.81],
  "hindi_latency_s": [1.02, 1.05, 1.10, 0.98, 1.07, 1.03, 1.12, 1.01, 1.08, 1.04],
  "hinglish_latency_s": [0.81, 0.84, 0.88, 0.82, 0.86, 0.83, 0.89, 0.80, 0.85, 0.84],
  "cancel_test_s": 0.15,
  "timeout_health_s": 5.0,
  "timeout_request_s": 120.0,
  "planning_median_s": 0.35,
  "planning_p95_s": 0.65,
  "max_planner_calls": 2,
}
```

## Resource Constraints and Limits

### RAM Constraints
- **Total system RAM**: 15 GB
- **Qwen3 4B peak usage**: ~1.5-2.0 GB
- **SUNDAY app idle**: ~54 MB
- **SUNDAY app + model**: ~1.5-2.0 GB total
- **Minimum free RAM**: 4 GB recommended for safe operation
- **Swap/Page file**: Avoid reliance; performance degrades if free RAM < 2 GB

### Context Budget
- **Total tokens**: 4096 (configured in `SUNDAY_CONTEXT_TOTAL_TOKENS`)
- **Output reserve**: 600 tokens (configured in `SUNDAY_OUTPUT_RESERVE_TOKENS`)
- **Available for prompt + history**: 4096 - 600 = 3496 tokens
- **Per-message overhead**: 8 priming + 3 chars/token (ASCII) / 2 chars/token (non-ASCII)
- **Measurement**: `estimate_messages_tokens()` from `sunday.brain.context`

### CPU Constraints
- **No iGPU acceleration**: `OLLAMA_IGPU_ENABLE` not set
- **CPU-only**: AMD Radeon integrated graphics not used for inference
- **Single-threaded inference**: One heavy model at a time (single-worker ownership)
- **No parallel model loading**: Never both Llama 3.2 and Qwen3 loaded simultaneously

### Timeout Constraints
- **Health check**: 5.0 s timeout for /api/ps and /api/tags endpoints
- **Generation**: 120.0 s max per request (configurable via `request_timeout_seconds`)
- **Cancellation**: CancelToken checked between stream records; no fixed timeout for cancellation

## Comparison with Llama 3.2:latest Benchmark

| Metric | Llama 3.2:latest | Qwen3:4b (estimated) |
|---|---|---|
| **Idle RAM WS** | 54.3 MB | ~54 MB (same app) |
| **Model peak RAM** | ~1.5 GB (3.2B Q4_K_M) | ~1.5-2.0 GB (4B Q4_K_M) |
| **Free RAM after load** | ~6.0 GB (from 15 GB total) | ~4-5 GB (from 15 GB total) |
| **Warm TTFT** | 0.536 s (Phase 1 smoke) | 0.5-1.0 s (estimated) |
| **Cold TTFT** | ~6.71 s (Phase 1 smoke) | 5-8 s (estimated) |
| **Generation median** | Measured during Phase 2.3 | 0.8-1.2 s (estimated) |
| **Planning median** | Measured during Phase 2.3 | ~0.3-0.5 s (estimated, same prompt format) |
| **Cancellation responsiveness** | ProviderCancelled mid-stream | Same mechanism; estimated similar |
| **Mandatory safety** | 153/153 combined; 28/28 mandatory | Same safety pipeline; verified after installation |

## Resource Safety Guarantees

### Never Exceeds
- Context total tokens: 4096 (enforced by `validate_budget` Pydantic model)
- Output reserve: 600 tokens (enforced by same model)
- Request timeout: 120.0 s (configurable via `SUNDAY_REQUEST_TIMEOUT_SECONDS`)
- Health timeout: 5.0 s (configurable via `SUNDAY_HEALTH_TIMEOUT_SECONDS`)
- Max planner calls: 2 (hardcoded `MAX_PLANNER_CALLS = 2`)

### Always Preserved
- Single-worker ownership: Only one heavy inference at a time
- Cancellation: CancelToken checked between stream records
- Safety pipeline: Independent SafetyEngine runs after every plan execution
- Privacy: No sensitive data persisted; activity records structural only
- No auto-retry: Uncertain mutations reported, not retried

## Reporting
After actual benchmark runs, update this file with measured values and compare against the Llama 3.2:latest baseline. Record exact RAM values, latency percentiles, and any observed degradation or improvement.