# Capability Matrix

Legend: **SIM** = implemented and simulated only · **TEST** = covered by automated tests ·
**LIVE** = measured with the real local model · **PARTIAL** · **MISSING** · **FUTURE** (not approved).

| Capability | Status | Evidence |
|---|---|---|
| Desktop chat window (CustomTkinter) | SIM, TEST | `ui/app.py`, `test_ui.py`, `test_agent_ui.py` |
| Streaming replies | TEST | session + UI tests |
| Stop / clear / retry / resize / shutdown | TEST | UI tests |
| EN / HI / Hinglish text rendering | TEST | UI + intent tests |
| Ollama provider (loopback only, verified model) | TEST | `test_ollama_provider.py` |
| Optional LM Studio provider | TEST (mocked) | `test_lmstudio_provider.py`; not live-benchmarked |
| Structured JSON planning + one bounded repair | TEST, LIVE | `test_planner.py`; live evaluations |
| Intent recognition / deterministic routing | TEST, LIVE | `test_intent.py`; 100% on deterministic cases |
| Multi-command deterministic plans | TEST | shared verbs, mixed operations, ordering |
| Semantic validation (requirements, justification, grounding) | TEST | `test_semantic.py`, `test_phase2_2_*` |
| Policy engine (allow/confirm/block) | TEST | `test_policy_approval.py`, security tests |
| Single-use bound approvals | TEST | approval tests |
| Simulated execution + independent verification | TEST | `test_simulation.py`, task-manager tests |
| ResourceGuard RAM protection | TEST | `test_resources.py` |
| 25 registered simulated tools | TEST | `test_registry.py`; all simulated |
| Real application/window control | FUTURE | none - Phase 3 |
| Real file management | FUTURE | none |
| Brave browser automation | FUTURE | none |
| Web search / summarization (simulated only) | SIM | mock browser tools |
| Voice input / TTS / wake word | FUTURE | none |
| Persistent memory / personalization | FUTURE | none |
| Mobile PWA / remote access / cloud AI | FUTURE | none |
| Packaging / installer / auto-update | FUTURE | none |

## Language support (verified evidence)
English, Hindi (Devanagari) and Hinglish commands: deterministic patterns and tests exist for
app open, volume, brightness, battery, memory, status, search, and mixed note/file browser
clauses. Devanagari digits are accepted by the numeric parser. Weaknesses are recorded in the
issue registry (ML-001..003, word order HG001/HG012, model multi-step omission).
