# Sodium Source Architecture & Engineering Principles (`src/`)

Sodium is engineered as a **layered, deterministic reasoning system** that cleanly separates natural-language surface normalization from formal Boolean proof search.

---

## Core Software Engineering Principles

1. **Strict Separation of Concerns (Frontend ↔ Compiler ↔ Solver)**:
   - **Surface Normalization** ([cases/regex_cases.py](cases/regex_cases.py)) and **Classical NLP** ([NLP/README.MD](NLP/README.MD)) translate plain English into a validated Intermediate Logic Representation (ILR) and DIMACS CNF.
   - **C11 CDCL Core** ([SAT/README.md](SAT/README.md)) operates purely on integer literals and clauses—never on raw text—keeping the proof engine small, fast, and auditable.
   - **Orchestrator & UI** ([InterfaceAndUI/README.md](InterfaceAndUI/README.md)) handle I/O, HTTP serving, desktop rendering, and process isolation.

2. **Contract-First Validation (Fail-Fast Boundaries)**:
   - Every NLP-compiled formula must pass `SodiumCNFRequest` schema validation ([NLP/cnf_contract.py](NLP/cnf_contract.py)) before crossing the ctypes/subprocess boundary into C.
   - In C, [API.c](API.c) and [sat_api.c](SAT/sat_api.c) enforce hard bounds (`SODIUM_MAX_VARIABLES`, `SODIUM_MAX_CLAUSES`, `SODIUM_MAX_CLAUSE_SIZE`) and reject malformed inputs early.

3. **Zero-Guessing Determinism**:
   - No LLMs, probabilistic heuristics, or external network calls are used in constraint compilation.
   - Given the same input, `EntityResolver` ([NLP/NLPAlgo/entity_extraction/distance_matcher.py](NLP/NLPAlgo/entity_extraction/distance_matcher.py)) assigns identical, lexically ordered variable IDs, guaranteeing reproducible CNF output.

4. **Bounded Resource & Watchdog Safety**:
   - **Memory Safety**: Arena allocation ([SAT/CDCL/memory.c](SAT/CDCL/memory.c)) with 64-bit overflow checks and clean unwinding on allocation failure.
   - **Time & Concurrency**: Cooperative `deadline_ms` and `interrupt_flag` checks inside [CDCL.c](SAT/CDCL/CDCL.c) prevent hangs; [sodium_orchestrator.c](sodium_orchestrator.c) caps concurrent HTTP clients (32), NLP workers (2), and payload size (2 MB).

5. **Non-Blocking UI & Thread Isolation**:
   - The native Dear ImGui desktop app ([InterfaceAndUI/userInterface.cpp](InterfaceAndUI/userInterface.cpp)) runs solver jobs on a worker `std::thread` with `PollAsyncResults()` and cooperative `sodium_api_interrupt()` cancellation so the UI stays responsive at 60 FPS.

---

## Sub-Modules

- [SAT/README.md](SAT/README.md) — C11 CDCL SAT Solver Core
- [NLP/README.MD](NLP/README.MD) — Deterministic Plain-English to CNF Pipeline
- [InterfaceAndUI/README.md](InterfaceAndUI/README.md) — Desktop Studio, CLI & Embedded HTTP Server
