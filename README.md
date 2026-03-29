# HandsClaw 🦀

**HandsClaw** (inspired by OpenClaw) is an advanced AI Agent framework designed to act as a complete **Company Simulator** rather than a traditional, single-agent personal assistant. In HandsClaw, intelligent AI entities collaborate as a cohesive corporation, utilizing a fully decoupled architecture to simulate Departments, Managers, and Workers interacting within a professional organization.

## 🏢 Vision: The Agent Team as a Company

Most AI frameworks treat agents as chained scripts or isolated bots. HandsClaw revolutionizes this by introducing the **Company Metaphor**:
- **Organization Structure:** Agents have distinct roles (`CEO`, `Developer`, `HR`, `Support`).
- **Departments:** Agents are grouped into functional departments dynamically via configuration.
- **Workflow:** Tasks are not passed through direct function calls. Instead, they circulate through a centralized "Virtual Office" (the MessageBus) where departments collaborate asynchronously to complete complex objectives. 

If you want a personal assistant, write a script. If you want to build an automated enterprise, build with **HandsClaw**.

---

## ✨ Key Features

1. **Infrastructure as Code (IaC) for "Hiring":**
   Agents, Departments, and Roles are distinctly separate from the core Python codebase. You don't hardcode agents; you "hire" them dynamically using structured `.yaml` files.
   
2. **Single-Queue Centralized Message Bus:**
   Zero direct component dependencies. No agent imports another agent's code. Every action, request, and internal thought is broadcasted as an event onto a centralized `MessageBus` powered by a high-performance single `asyncio.Queue`.
   
3. **Decoupled & Deterministic:** 
   The simulation ensures predictability. Each Message and Agent guarantees robust and idempotent execution flows, minimizing unexpected agent looping.
   
4. **Bi-directional Integration:**
   Built-in seamless integration with Telegram (`python-telegram-bot`) to act as the primary interface for users to monitor the company and issue high-level directives.
   
5. **Universal LLM Provider Interface:**
   The framework is fundamentally LLM-agnostic, providing a unified abstraction over local and cloud models. Effortlessly scale from small Local Models (Ollama) to highly capable Commercial Solutions (OpenAI, Google Gemini) on a per-agent basis.

---

## 🛠️ Tech Stack

HandsClaw relies entirely on modern Python paradigms to achieve a single-threaded but fully asynchronous, high-concurrency execution environment:

- **Core Runtime:** Python 3.12+ 
- **Concurrency:** `asyncio` (Single-threaded asynchronous design)
- **Configuration (IaC):** `pyyaml`
- **External Interfaces:** `python-telegram-bot`
- **LLM Integrations:** `google-genai`, `openai`, `ollama` (Local API)

---

## 📂 Modular Architecture Structure

```text
HandsClaw/
├── config/                  # Defined 'Company' YAML files (Agents, Departments)
├── docs/                    # Architectural Specifications
├── src/
│   ├── agents/              # Abstract 'Worker' Implementations
│   ├── core/                # The Message Bus (Mediator) and base routines
│   ├── handlers/            # System & External Interface implementations (Telegram)
│   ├── models/              # Immutable Pydantic Schemas (Messages)
│   ├── providers/           # API wrapper interfaces (Gemini, OpenAI, Ollama)
│   ├── utils/               # Bootstrappers and Config Loaders
│   └── cli.py               # The CLI startup script
└── requirements.txt         # Package dependencies
```

---

## 🚀 Getting Started

To run the HandsClaw simulator on your local machine:

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd HandsClaw
   ```

2. **Setup virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure the environment**:
   Copy `.env.example` to `.env` and fill in your API keys:
   ```bash
   cp .env.example .env
   # Edit .env and add your TELEGRAM_BOT_TOKEN and OPENAI_API_KEY
   ```

4. **Launch the simulator**:
   ```bash
   # Running the main entry point
   python3 -m src.cli
   
   # Or specify a custom config and enable verbose logging
   python3 -m src.cli --config config/agents.yaml --verbose
   ```

## ⚙️ Environment Configuration

HandsClaw uses a `.env` file for secrets and backend settings. Key variables include:

- `TELEGRAM_BOT_TOKEN`: Your bot token from Telegram's @BotFather.
- `OPENAI_API_KEY`: Required for OpenAI-based agents.
- `GEMINI_API_KEY`: Required for Google Gemini-based agents.
- `LOG_LEVEL`: Set to `DEBUG`, `INFO`, `WARNING`, or `ERROR` (Default: `INFO`).

---

## 📚 Documentation


The technical documentation for HandsClaw is split into dedicated, in-depth architectural documents inside the `docs/` folder:

1. [High-Level Architecture (HLD)](docs/ARCHITECTURE_HLD.md)
   *Understanding the Company Metaphor, System Architecture, and high-level Message Flows.*
2. [Low-Level Technical Specs (LLD)](docs/TECHNICAL_SPEC_LLD.md)
   *Core classes, the `Agent` interface, YAML schemas, and dynamic provider connections.*
3. [Interface Contracts](docs/INTERFACE_CONTRACT.md)
   *Data schemas for Messages, standard routing logic, and metadata structures.*
