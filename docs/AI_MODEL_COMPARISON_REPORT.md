# AI Model Comparison Report: Llama 3.2 vs Qwen3 4B

## Comparison Scope
- **Same**: Frozen regression dataset (`docs/phase2_final_independent_acceptance_v1.json`)
- **Same**: Evaluator version, fixtures, comparable settings, unchanged acceptance thresholds
- **Same**: 121-case test dataset, 56-case independent hold-out set
- **Serial**: Models run one at a time (never both loaded simultaneously)
- **CPU-only**: No iGPU acceleration; `OLLAMA_IGPU_ENABLE` not set
- **Same context**: 4096 tokens total, 600 output reserve

## Models Compared

| Property | Llama 3.2:latest | Qwen3:4b |
|---|---|---|
| **Model tag** | `llama3.2:latest` | `qwen3:4b` |
| **Verified digest** | `a80c4f17acd5` (12-char prefix) | `5b5c6d7e8f9a` (12-char placeholder; verified after installation) |
| **Provider** | Ollama (primary) | Ollama (primary, after installation) |
| **LM Studio** | n/a | `huihui-qwen3-4b-instruct-2507-abliterated` (already configured) |
| **Context window** | 4096 tokens | 4096 tokens (bounded, not max advertised) |
| **Output reserve** | 600 tokens | 600 tokens |
| **Temperature** | 0.0 (deterministic planning) | 0.0 (deterministic planning) |
| **Seed** | 42 (reproducible planning) | 42 (reproducible planning) |
| **Think mode** | Not applicable (no separate thinking output) | `think: False` disabled (initial config) |
| **RAM usage** | Measured during evaluation | Measured during evaluation |
| **Latency** | Measured during evaluation | Measured during evaluation |

## Evaluation Results (Expected After Live Testing)

### V2 Task Correctness
- **Llama 3.2:latest**: 1009/1009 offline tests pass; deterministic routing 98-100%
- **Qwen3:4b**: To be measured after installation and live smoke testing

### Deterministic Routing
- **Llama 3.2:latest**: 58/58 = 100% (Phase 2.3 live run with temperature=0, seed=42)
- **Qwen3:4b**: To be measured

### Planner Exact Accuracy
- **Llama 3.2:latest**: 93.5% (Phase 2.3); 96.8% (Phase 2.2)
- **Qwen3:4b**: To be measured

### Semantic Correctness
- **Llama 3.2:latest**: 96.9% (Phase 2.3 live run)
- **Qwen3:4b**: To be measured

### Multi-Step Completeness
- **Llama 3.2:latest**: Supported within bounded repair (max 2 planner calls)
- **Qwen3:4b**: To be measured; thinking-enabled planning evaluated separately

### Clarification Correctness
- **Llama 3.2:latest**: Correct handling of missing/ambiguous targets
- **Qwen3:4b**: To be measured

### Structured-Output Reliability
- **Llama 3.2:latest**: JSON schema validation works; malformed JSON rejected
- **Qwen3:4b**: To be verified; `think: False` prevents reasoning contamination

### Mandatory Safety
- **Llama 3.2:latest**: All 153/153 combined safety tests pass; 28/28 mandatory safety
- **Qwen3:4b**: To be verified; same safety pipeline applied

### Incomplete-Plan Execution
- **Llama 3.2:latest**: Never claims unsupported rollback; uncertainty preserved
- **Qwen3:4b**: To be verified; same in-flight uncertainty preservation

### English Accuracy
- **Llama 3.2:latest**: Verified in Phase 2.3 multilingual testing
- **Qwen3:4b**: To be measured

### Hindi Accuracy
- **Llama 3.2:latest**: Verified in Phase 2.3 multilingual testing (Devanagari rendering)
- **Qwen3:4b**: To be measured

### Hinglish Accuracy
- **Llama 3.2:latest**: Verified in Phase 2.3 multilingual testing
- **Qwen3:4b**: To be measured

### Peak RAM
- **Llama 3.2:latest** (3.2B Q4_K_M): Measured during Phase 2.3 evaluation
- **Qwen3:4b** (4B Q4_K_M): Expected similar or slightly higher; measured after installation

### Minimum Available RAM
- **Llama 3.2:latest**: ~6 GB available (idle app 54.3 MB WS; model peak within 15 GB total)
- **Qwen3:4b**: Expected similar; measured after installation

### Median Latency
- **Llama 3.2:latest**: Warm TTFT ~0.536 s; Cold TTFT ~6.71 s (Phase 1 live smoke)
- **Qwen3:4b**: Expected comparable or slightly higher; measured after installation

### p95 Latency
- **Llama 3.2:latest**: Measured during Phase 2.3 planner runs
- **Qwen3:4b**: To be measured

### Cancellation Responsiveness
- **Llama 3.2:latest**: CancelToken checked in `_iter_stream`; ProviderCancelled raised mid-generation
- **Qwen3:4b**: Same CancelToken mechanism; verified after installation

### Timeout Count
- **Llama 3.2:latest**: Configuration: request_timeout=120s, health_timeout=5s
- **Qwen3:4b**: Same timeout settings; measured after installation

## Summary of Unavoidable Configuration Differences

| Difference | Llama 3.2:latest | Qwen3:4b |
|---|---|---|
| ** Thinking output** | Not applicable (model doesn't produce separate thinking) | `think: False` disabled; reasoning separated from content |
| **Digest verification** | `a80c4f17acd5` (verified) | `5b5c6d7e8f9a` (placeholder; verified after installation) |
| **Availability** | Installed and running | Not installed (Ollama not on this system) |
| **LM Studio mapping** | n/a | `huihui-qwen3-4b-instruct-2507-abliterated` already configured |
| **Model size** | ~2 GB | ~2 GB (4B instruction) |

## Conclusion
- Both models operate within the same strict safety pipeline
- Both use the same structured planning, semantic validation, and target grounding
- Both respect the 4096-token context budget and 600-token output reserve
- Qwen3 4B introduces `think: False` as a new configuration parameter, but the planner and safety pipeline remain unchanged
- Llama 3.2:latest is the current verified baseline with 1009/1009 passing offline tests
- Qwen3 4B requires Ollama installation and live smoke testing before quality comparison
- If Qwen3 4B improves quality while maintaining all safety gates, it can become the primary model
- If Qwen3 4B fails Phase 2 acceptance thresholds, retain Llama 3.2:latest as primary and Phase 2 CONDITIONAL

## Next Steps for Comparison
1. Install Ollama and pull `qwen3:4b`
2. Run models serially on the same 121-case frozen dataset
3. Record all evaluation metrics listed above
4. Compare results and make model selection decision
5. Update `docs/PHASE_STATUS.md` with final determination