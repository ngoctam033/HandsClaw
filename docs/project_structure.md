# HandsClaw Project Structure

```text
.
├── config/
│   └── agents.yaml
├── docs/
│   ├── ARCHITECTURE_HLD.md
│   ├── DATA_FLOW_PROCESSING.md
│   ├── INFRASTRUCTURE_OPS.md
│   ├── INTERFACE_CONTRACT.md
│   ├── INTERFACE_INTEGRATION.md
│   ├── project_structure.md
│   └── TECHNICAL_SPEC_LLD.md
├── scripts/
│   ├── test_agent_execute.py
│   └── test_agent_loader.py
├── src/
│   ├── agents/
│   │   ├── __init__.py
│   │   └── base_agent.py
│   ├── core/
│   │   ├── base.py
│   │   └── bus.py
│   ├── handlers/
│   │   ├── system_handler.py
│   │   └── telegram_interface.py
│   ├── models/
│   │   └── message.py
│   ├── providers/
│   │   ├── base_provider.py
│   │   ├── factory.py
│   │   ├── gemini_provider.py
│   │   ├── ollama_provider.py
│   │   └── openai_provider.py
│   └── utils/
│       └── loader.py
├── tasks/
│   ├── tasks_28_03_2026.md
│   └── tasks_29_03_2026.md
├── README.md
└── requirements.txt
```

This document provides an overview of the directory structure and file responsibilities within the HandsClaw AI Agent framework.


## Root Directory

- `README.md`: Project overview and setup instructions.
- `requirements.txt`: Python dependencies.
- `.gitignore`: Files and directories to be ignored by Git.

---

## 📂 `config/`
Contains declarative configuration files that define the "Company" structure.
- `agents.yaml`: Manifest defining departments, agents, their roles, and LLM provider settings.

## 📂 `docs/`
Technical documentation and architectural blueprints.
- `ARCHITECTURE_HLD.md`: High-Level Design (HLD) covering the overall architecture and component interactions.
- `DATA_FLOW_PROCESSING.md`: Data Flow Diagrams (DFD), Data Dictionary, and ETL process overview.
- `INFRASTRUCTURE_OPS.md`: Deployment, CI/CD, and Monitoring/Logging Strategy.
- `INTERFACE_CONTRACT.md`: Universal `Message` schema and data standards.
- `INTERFACE_INTEGRATION.md`: Internal Bus "API" documentation and component handshake flows.
- `TECHNICAL_SPEC_LLD.md`: Low-Level Design (LLD) detailing class hierarchies, registries, and core logic.
- `project_structure.md`: (This file) Overview of the codebase and directory tree.


## 📂 `src/`
The core logic of the HandsClaw system.

### 📂 `src/agents/`
Agent-specific logic and registration.
- `__init__.py`: Contains the `AGENT_REGISTRY` mapping string types to Python classes for dynamic loading.
- `base_agent.py`: Defines the foundational `Agent` class and the `execute` loop.

### 📂 `src/core/`
The "Infrastructure" layer that powers the framework.
- `base.py`: Defines `BaseEntity` with deterministic ID generation logic.
- `bus.py`: The `MessageBus` implementation (Mediator Pattern) using `asyncio.Queue`.

### 📂 `src/handlers/`
External boundaries and system-level message routing.
- `system_handler.py`: Base logic for routing traffic between external interfaces and the bus.
- `telegram_interface.py`: Concrete implementation for connecting with the Telegram Bot API.

### 📂 `src/models/`
Strict data schemas.
- `message.py`: The Pydantic `Message` model ensuring immutable, validated event objects.

### 📂 `src/providers/`
Abstractions for connecting to Large Language Models (LLMs).
- `base_provider.py`: The `LLMProvider` interface.
- `factory.py`: Centralized factory for instantiating concrete providers based on config.
- `gemini_provider.py`, `openai_provider.py`, `ollama_provider.py`: Concrete integrations for different model backends.

### 📂 `src/utils/`
Common utility functions.
- `loader.py`: The `AgentLoader` responsible for bootstrapping the system from YAML configurations.

---

## 📂 `scripts/`
Maintenance and verification tools.
- `test_agent_execute.py`: Verification script for the Agent execution loop.
- `test_agent_loader.py`: Verification script for dynamic YAML loading.

## 📂 `tasks/`
Historical and active task logs.
- `tasks_YY_MM_DD.md`: Daily progress and roadmap tracking.
