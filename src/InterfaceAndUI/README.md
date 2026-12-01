# Desktop Studio, HTTP Server & CLI (`src/InterfaceAndUI/`)

Sodium ships both a **native C++ Desktop Application** and an **embedded C11 HTTP Daemon + Web Studio** backed by the same CDCL solver core.

## Key Files

| Component | File | Purpose |
| :--- | :--- | :--- |
| **Desktop Studio (Dear ImGui)** | [userInterface.cpp](userInterface.cpp) / [userInterface.h](userInterface.h) | Native GLFW + OpenGL3 GUI with async solver thread and responsive Halt button |
| **CLI & HTTP Daemon** | [../sodium_orchestrator.c](../sodium_orchestrator.c) | Headless CLI (`--file`, `--json`, `--dimacs`, `--nlp`), embedded HTTP server (`--serve`), and Web SPA |
| **DIMACS / C API Bridge** | [../API.c](../API.c) / [../API.h](../API.h) | DIMACS parser with bounds checking and solver dispatch |
| **Action Logger** | [../Common/logger.c](../Common/logger.c) / [../Common/logger.h](../Common/logger.h) | Thread-safe structured logging to `sodium.log` |
| **Cloud Container** | [../../Dockerfile](../../Dockerfile) / [../../render.yaml](../../render.yaml) | Multi-stage non-root Docker build and Render deployment config |

## Execution Modes

```sh
# 1. Native Desktop Application
make && ./sodium --gui

# 2. Web Studio & REST API Server
make server && ./sodium --serve --port 8080

# 3. Headless CLI
./sodium --file problem.cnf
./sodium --nlp "If the server crashes, backup starts. The server crashes."
```

## Server Security & Concurrency

- **Connection Pool**: Up to 32 concurrent HTTP clients (`503 Service Unavailable` when saturated), 10s socket timeouts, 2 MB payload cap (`413 Payload Too Large`).
- **NLP Worker Guard**: Max 2 concurrent Python NLP subprocesses (`429 Too Many Requests` when saturated).
- **Optional Auth & CORS**: Configurable via `SODIUM_API_KEY` and `SODIUM_ALLOWED_ORIGIN`.
