# HandsClaw Infrastructure & Operations

This document outlines the deployment, monitoring, and operational lifecycle of the HandsClaw simulator.

## 1. Deployment Diagram

HandsClaw is designed to be fully containerized, ensuring consistent behavior across local development and production cloud environments.

```mermaid
graph LR
    LocalHost[Local OS]
    DockerCont[Docker Container]
    AppInstance[HandsClaw Python Instance]
    EnvFile[.env (Secrets)]
    BusInstance[MessageBus]

    LocalHost -- "Mounts /config" --> DockerCont
    LocalHost -- "Mounts /workspace" --> DockerCont
    DockerCont -- "Runs" --> AppInstance
    EnvFile -- "Injects Keys" --> AppInstance
    AppInstance -- "Coordinates" --> BusInstance
```

## 2. CI/CD Pipeline

The framework uses GitHub Actions (or similar) to automate code quality and deployment.

| Stage | Tool | Purpose |
|---|---|---|
| **Lint** | `flake8` / `black` | Formatting and static analysis. |
| **Test** | `pytest` | Unit testing of core Bus and Agents. |
| **Build** | `docker build` | Creating a production-ready image. |
| **Deploy** | `docker compose up` | Orchestration of the persistent simulator. |

## 3. Monitoring & Logging Strategy

HandsClaw implements a centralized logging strategy for all decoupled components.

- **Standard Library `logging`**: Centralized setup via `src/utils/logger.py` to capture internal Bus events, Agent processing, and Interface status.
- **Log Format**: `%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(funcName)s() - %(message)s`

- **Telemetry**: Success and Failure metrics are tracked in the `metadata` of every `Message` object.
- **Error Tracking**: `MessageBus.start()` wraps all dispatch calls in a generic `try...except` block, ensuring a single errant agent never crashes the entire company loop. Logs detail the specific Topic providing context during failure.
