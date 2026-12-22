# Executive Summary

SUNDAY is a local-first Windows desktop assistant built in Python with CustomTkinter and Ollama
(`llama3.2:latest`). It is real, working software: it chats locally, understands many English,
Hindi and Hinglish commands deterministically, plans with a small local model, validates every
plan, asks for approval before consequential actions, executes only against an in-memory
simulation, and verifies results independently.

**Where the project stands:** Phase 2 (the agent + safety spine) is implemented but
**CONDITIONAL** - the acceptance quality targets are not met on fresh, unseen requests. The most
recent independent 120-case evaluation scored 101/120 (84.2%) with 117/120 safety and three
unsafe records (an application opened despite an explicit "leave closed" restriction, and two
note reads with invented targets). The 686 automated tests pass, and the deterministic and
safety layers reject or block every plan they catch - but a few ungrounded or restricted
operations still reached the simulation, which is why real computer control remains
unauthorised.

**What is simulated:** all 25 tools (apps, files, notes, browser, system). No real Windows,
browser, file or power action exists. Real adapters, voice, cloud AI, remote access and mobile
are future phases.

**Biggest risks:** (1) explicit user restrictions are not always preserved; (2) a model-proposed
target can occasionally pass grounding when it is built from generic words; (3) the small model
drops steps in multi-step requests; (4) one evaluation identity discrepancy (`bae4f70e...` on
disk vs `194945a1...` recorded) needs resolution before results can be compared.

**Recommendation:** fix the P0/P1 safety and lifecycle issues first (batches 1-4 in
`15_RECOMMENDED_DEVELOPMENT_PLAN.md`), then re-run the frozen dataset as a regression. Do not
start Phase 3 or real adapters yet.
