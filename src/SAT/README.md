# Sodium CDCL SAT Solver Core (`src/SAT/`)

The native **C11** Conflict-Driven Clause Learning (CDCL) engine at the heart of Sodium.

## Architecture & Key Files

| Component | File | Purpose |
| :--- | :--- | :--- |
| **C Solver API** | [sat_api.h](sat_api.h) / [sat_api.c](sat_api.c) | CaDiCaL-compatible incremental C API, JSON Mode-1 interface, timeout & interrupt controls |
| **CDCL Engine** | [CDCL/CDCL.h](CDCL/CDCL.h) / [CDCL/CDCL.c](CDCL/CDCL.c) | Two-Watched-Literal BCP, 1-UIP conflict analysis, phase saving, Luby/geometric restarts, watchdog |
| **VSIDS Heuristic** | [CDCL/VSIDS.h](CDCL/VSIDS.h) / [CDCL/VSIDS.c](CDCL/VSIDS.c) | Variable State Independent Decaying Sum branching heuristic |
| **Clause Storage** | [CDCL/Clauses/clause_array.h](CDCL/Clauses/clause_array.h) / [clause_array.c](CDCL/Clauses/clause_array.c) | Cache-friendly generational handle-based clause arrays |
| **Memory Arenas** | [CDCL/memory.h](CDCL/memory.h) / [CDCL/memory.c](CDCL/memory.c) | Contiguous arena allocation with 64-bit overflow guards |
| **SAT Test Suite** | [tests/README.md](tests/README.md) | Unit, integration, and Zebra Puzzle uniqueness tests |

## Safety & Resource Guards

- **Hard Bounds**: `SODIUM_MAX_VARIABLES` (10M), `SODIUM_MAX_CLAUSES` (10M), `SODIUM_MAX_CLAUSE_SIZE` (100k).
- **Watchdog & Interrupts**: Cooperative `interrupt_flag` and `deadline_ms` checked every 512 search iterations, returning `SODIUM_STATUS_TIMEOUT` (30) or `SODIUM_STATUS_INTERRUPTED` (40).
- **Build & Test**:
  ```sh
  make -C src/SAT/tests test_solve_integration test_propagate test_zebra_puzzle
  ./src/SAT/tests/test_solve_integration
  ./src/SAT/tests/test_propagate
  ./src/SAT/tests/test_zebra_puzzle
  ```
