# Classical NLP to CNF (`src/NLP/`)

Sodium's natural-language entry point is a **100% deterministic, zero-LLM, local** pipeline that compiles plain-English constraints into validated DIMACS CNF.

## Compilation Flow & Key Files

| Stage | File | Responsibility |
| :--- | :--- | :--- |
| **Pipeline Coordinator** | [NLPAlgo/classical_pipeline.py](NLPAlgo/classical_pipeline.py) | Orchestrates normalization, parsing, resolution, CNF compilation, and solving |
| **Plain-English Surface Rewriter** | [../cases/regex_cases.py](../cases/regex_cases.py) | Fault-tolerant rewriting (`what if`, `if-else`, `unless`, `whether`, `either/neither`, typos, contractions) |
| **Tokenizer & Sentence Splitter** | [NLPAlgo/tokenization_normalization/math_tokenizer.py](NLPAlgo/tokenization_normalization/math_tokenizer.py) | Math shielding, sentence segmentation, discourse linking (`Otherwise, ...`), and operator tokenization |
| **Dependency Parser** | [NLPAlgo/syntactic_parsing/dependency_parser.py](NLPAlgo/syntactic_parsing/dependency_parser.py) | Precedence-aware recursive-descent parser and copular/auxiliary/modal negation (`is not`, `does not`, `cannot`) |
| **Entity Resolution** | [NLPAlgo/entity_extraction/distance_matcher.py](NLPAlgo/entity_extraction/distance_matcher.py) | Canonical proposition deduplication and [DynamicDomainMatrix](NLPAlgo/entity_extraction/domain_matrix.py) grounding |
| **Tseitin CNF Compiler** | [NLPAlgo/logical_to_cnf.py](NLPAlgo/logical_to_cnf.py) | Exact Tseitin transformation into DIMACS clauses |
| **Contract & C Bridge** | [cnf_contract.py](cnf_contract.py) / [solver_bridge.py](solver_bridge.py) | Pydantic `SodiumCNFRequest` schema validation and ctypes C solver bridge |
| **NLP Test Suite** | [tests/README.md](tests/README.md) | Unit, relational, Space Habitat, and plain-English robustness tests |

## Run & Test

```sh
python3 -m src.NLP.NLPAlgo.classical_pipeline \
  --text "If the engine is running then the battery is connected." \
  --solve
```

Run the full NLP test suite:
```sh
.venv/bin/python3 -m unittest discover -s src/NLP/tests -v
```
