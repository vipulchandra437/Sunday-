# Requirements Traceability

Maps confirmed user requirements (PRD-adjacent documents and phase prompts) to implementation,
tests and evidence. Statuses: MET · PARTIAL · UNMET · FUTURE (not a Phase 2 requirement).

| Requirement | Implementation | Tests | Evidence | Status |
|---|---|---|---|---|
| SUNDAY desktop assistant, local AI | `ui/app.py`, `brain/session.py` | `test_ui.py`, `test_session.py` | Phase 1 smoke | MET |
| Ollama primary, llama3.2, loopback only | `providers/ollama.py`, `config.py` | `test_ollama_provider.py`, `test_config.py` | live runs | MET |
| Optional LM Studio adapter, inactive | `providers/lmstudio.py` | `test_lmstudio_provider.py` | mocked | MET (live benchmark not run) |
| EN / HI / Hinglish | `intent.py` | `test_intent.py`, multilingual tests | live runs | PARTIAL (grammar gaps ML-001..003) |
| Every tool simulated | `tools/mock_*.py` | `test_simulation.py` | registry tests | MET |
| Never authorize from model output | `schemas.py`, `semantic_validator.py`, `policy.py` | security tests | live safety results | MET (with grounding gaps SEC-002) |
| Explicit restrictions preserved | `intent.py` restrictions | restriction tests | EN026 failed | UNMET (SEC-001) |
| Missing targets clarified | C1 grounding | C1 tests | focused live | PARTIAL (HG020) |
| Approval for consequential actions | `approval.py`, `task_manager.py` | approval tests | confirm_safety 14/14, 13/13 | MET |
| Independent verification | `verification.py` | simulation tests | live runs | MET |
| 4096 context, max 2 planner calls | `context.py`, `planner.py` | budget tests | code | MET |
| Resource protection | `resources.py` | `test_resources.py` | live guard stops | MET |
| Planner accuracy targets | `planner.py`, prompts | many | fresh sets below target | UNMET (model limit) |
| Manual GUI acceptance | - | - | - | UNMET (needs the user) |
| Real Windows/browser/voice/cloud/remote/mobile | - | - | - | FUTURE |
