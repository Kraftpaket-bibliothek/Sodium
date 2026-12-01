<div align="center">

# Sodium
<img width="1536" height="1024" alt="Modern Na Emblem with Indian Flag Accent" src="https://github.com/user-attachments/assets/fe782949-42c1-41b2-9953-8bccacfefab6" />


### Industrial-Grade Automated Reasoning & Neuro-Symbolic Verification Engine
=======
<a href="https://www.producthunt.com/products/sodium?embed=true&amp;utm_source=badge-featured&amp;utm_medium=badge&amp;utm_campaign=badge-sodium" target="_blank" rel="noopener noreferrer"><img alt="Sodium - Neuro Symbolic Automated Reasoning Studio | Product Hunt" width="250" height="54" src="https://api.producthunt.com/widgets/embed-image/v1/featured.svg?post_id=1325565&amp;theme=dark&amp;t=1795370341383"></a>


[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg?style=for-the-badge)](LICENSE)
[![Language](https://img.shields.io/badge/Language-C11_%2F_Pure_C-00599C.svg?style=for-the-badge&logo=c)](https://en.wikipedia.org/wiki/C11_(C_standard_revision))
[![Core](https://img.shields.io/badge/Core-CDCL_%2B_VSIDS-orange.svg?style=for-the-badge)](src/SAT/README.md)
[![Architecture](https://img.shields.io/badge/Architecture-Classical_NLP_%2B_CDCL-8A2BE2.svg?style=for-the-badge)](src/NLP/README.MD)
[![Deterministic](https://img.shields.io/badge/Guarantees-100%25_Formal_Proof-purple.svg?style=for-the-badge)]()

**Turn plain-English business rules, compliance policies, and symbolic constraints into mathematically proven decisions — with zero LLM hallucinations.**

</div>

---

## Business Value

Organizations in **fintech, aerospace, healthcare, and infrastructure** rely on complex operational rules: SLAs, access policies, configuration constraints, and safety interlocks. When rules contradict each other or leave edge cases exposed, failures are expensive.

Sodium solves this deterministically:
- **Zero Hallucinations**: Every answer is backed by a formal Boolean proof (`SATISFIABLE` with a concrete assignment, or `UNSATISFIABLE` when rules conflict).
- **Plain-English Ready**: Business analysts and engineers can write everyday rules (*"If the server crashes, backup starts. Otherwise, standby stays idle."*) alongside formal DIMACS or JSON CNF.
- **Deploy Anywhere**: Run as a **cloud web service** ([Dockerfile](Dockerfile), [render.yaml](render.yaml)), a **native desktop studio** (`--gui`), or a **headless CLI** (`--file`, `--nlp`).

Access it here: https://sodium-j9sk.onrender.com/

---

## Documentation & Architecture Map

| Module | Sub-README | Key Source Files |
| :--- | :--- | :--- |
| **Engineering Principles & `src/` Overview** | [src/README.md](src/README.md) | Architecture, contract-first boundaries, determinism, and resource safety |
| **CDCL SAT Solver Core** | [src/SAT/README.md](src/SAT/README.md) | [CDCL.c](src/SAT/CDCL/CDCL.c), [sat_api.c](src/SAT/sat_api.c), [VSIDS.c](src/SAT/CDCL/VSIDS.c), [clause_array.c](src/SAT/CDCL/Clauses/clause_array.c), [memory.c](src/SAT/CDCL/memory.c) |
| **Plain-English NLP Engine** | [src/NLP/README.MD](src/NLP/README.MD) | [classical_pipeline.py](src/NLP/NLPAlgo/classical_pipeline.py), [regex_cases.py](src/cases/regex_cases.py), [math_tokenizer.py](src/NLP/NLPAlgo/tokenization_normalization/math_tokenizer.py), [dependency_parser.py](src/NLP/NLPAlgo/syntactic_parsing/dependency_parser.py), [distance_matcher.py](src/NLP/NLPAlgo/entity_extraction/distance_matcher.py) |
| **Desktop UI, CLI & HTTP Server** | [src/InterfaceAndUI/README.md](src/InterfaceAndUI/README.md) | [userInterface.cpp](src/InterfaceAndUI/userInterface.cpp), [sodium_orchestrator.c](src/sodium_orchestrator.c), [API.c](src/API.c), [logger.c](src/Common/logger.c) |
| **SAT Verification Suite** | [src/SAT/tests/README.md](src/SAT/tests/README.md) | [test_solve_integration.c](src/SAT/tests/test_solve_integration.c), [test_propagate.c](src/SAT/tests/test_propagate.c), [test_zebra_puzzle.c](src/SAT/tests/test_zebra_puzzle.c) |
| **NLP Verification Suite** | [src/NLP/tests/README.md](src/NLP/tests/README.md) | [test_logical_pipeline.py](src/NLP/tests/test_logical_pipeline.py), [test_plain_english_robustness.py](src/NLP/tests/test_plain_english_robustness.py), [test_space_habitat_nlp.py](src/NLP/tests/test_space_habitat_nlp.py) |

---

## Quickstart

### Build & Run
```sh
# Install Python dependency for the NLP pipeline
python3 -m pip install -r requirements.txt

# Build headless CLI + Web Server
make server

# Solve a plain-English rule set
./sodium --nlp "What if the server crashes, then backup starts. The server crashes."

# Start the Web Studio & REST API
./sodium --serve --port 8080
```

For full desktop GUI build instructions, server security controls, and test commands, see [src/InterfaceAndUI/README.md](src/InterfaceAndUI/README.md), [src/SAT/README.md](src/SAT/README.md), and [src/NLP/README.MD](src/NLP/README.MD).

---

## License

Licensed under the [Apache 2.0 License](LICENSE).
