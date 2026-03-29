# HandsClaw Low-Level Technical Specs (LLD)

## Core Classes and Hierarchy (Decoupled Registry Pattern)

> [!IMPORTANT]
> **Architectural Mandate:** HandsClaw enforces a strict `One-Class-Per-File` rule. Every class documented below must physically reside in its own isolated Python file within the `src/` modules.

The framework strictly enforces a zero-dependency contract between active processing units (like Bots, Handlers, and Agents) and relies solely on the **Mediator** (MessageBus) mapped by a central Service Registry. 

### Class Diagram: The Mediator Pattern

Below is the overarching class diagram detailing the relationships. Notice that **no direct associations exist** between `SystemHandler`, `Agent`, or any other high-level process; these instances only interact with the `MessageBus` object.

```mermaid
classDiagram
    %% Core Entities
    class BaseEntity {
        +String id
        +String name
        +generate_id(kwargs) String$
    }
    
    class MessageBus {
        -asyncio.Queue __queue
        -Dictionary Registry
        +getInstance() MessageBus
        +register(topic_id: str, callback: Callable)
        +dispatch(message: Message) async
        +publish(Message msg) async
        +start_loop() async
    }
    
    %% Subscribers
    class Agent {
        <<Abstract>>
        +String role
        +String department
        +Dictionary config
        +__init__(bus: MessageBus)
        +execute(Message msg)* async
        #_bind_provider() LLMProvider
    }
    
    class SystemHandler {
        -MessageBus bus
        +__init__(bus: MessageBus)
        +route_traffic(Message msg) async
    }
    
    class TelegramInterface {
        -String bot_token
        +__init__(bus: MessageBus, token: String)
        +start_polling() async
        +send_reply(message: Message) async
        -_on_receive_update(update) async
    }
    
    %% LLM Contracts
    class LLMProvider {
        <<Interface>>
        +generate(Prompt prompt)* async
    }
    
    class GeminiProvider {
        +generate(Prompt prompt) async
    }
    
    class OpenAIProvider {
        +generate(Prompt prompt) async
    }
    
    class OllamaProvider {
        +generate(Prompt prompt) async
    }
    
    %% Inheritance
    BaseEntity <|-- SystemHandler
    SystemHandler <|-- TelegramInterface
    BaseEntity <|-- MessageBus
    BaseEntity <|-- LLMProvider
    BaseEntity <|-- Agent
    
    %% Associations - all pointing to MessageBus
    Agent --> MessageBus : Publisher/Subscriber
    SystemHandler --> MessageBus : Publisher/Subscriber
    
    Agent --> LLMProvider : uses
    LLMProvider <|-- GeminiProvider
    LLMProvider <|-- OpenAIProvider
    LLMProvider <|-- OllamaProvider
    
    %% Utilities
    class AgentLoader {
        -MessageBus bus
        -String config_path
        +parse_and_load()
    }
    AgentLoader ..> MessageBus : registers agents
```

### 0. `BaseEntity` and Deterministic IDs
All entities in the system inherit from `BaseEntity`. It provides the `generate_id()` static method which calculates a deterministic `SHA-256` hash based on the provided JSON-serialized kwargs (like name, role). This prevents identical duplicated agents from causing routing collisions.

### 1. The `MessageBus` (The Registry & Mediator)
The `MessageBus` is a singleton instance representing the core **Mediator** of the architecture wrapping around the single `asyncio.Queue`. 

**The Callback Registry Logic:**
It replaces direct object referencing with two critical methods to implement the Pub/Sub logic natively:
- `register(topic_id: str, callback: Callable)`: Allows external components to map their internal methods to specific string Topics (e.g., `'engineering.dev'`). The `Registry` dictionary tracks this mapping.
- `dispatch(message: Message)`: When the async loop dequeues a message from the queue, `dispatch` inspects the `Message.target_id`. If `target_id` matches a `topic_id` in the `Registry`, it executes the mapped `callback`.

**Fault Tolerance:**
Because the entire workflow natively runs on single-threaded `asyncio`, these dispatches execute concurrently. The `MessageBus.start()` loop wraps every `dispatch()` execution inside a protective `try...except` block; ensuring that an errant unhandled exception inside a specific Agent's callback never crashes the overarching Company Simulator.

### 2. `Agent` (Abstract Subscriber Interface)
A template outlining what a "Worker" entails within the simulator, functioning fundamentally as an Event Subscriber. 

**Auto-Subscription:**
- `__init__(bus: MessageBus)`: When an Agent is instantiated natively via the `CompanyBuilder`, it automatically receives a reference to the singleton `MessageBus`. 
- Utilizing its own deterministic ID string (or designated topic), the `Agent` instantly executes:
  `self.bus.register(self.topic_id, self.execute)`
- `execute(Message msg) async`: This is the mandated asynchronous callback. Any message matching the agent's topic routed through `dispatch()` will trigger this function.

### 3. `TelegramInterface` (Real Boundary)
A concrete implementation of `SystemHandler` connecting the HandsClaw internal bus to the real Telegram Bot API.

**Technical Integration:**
- **Library**: `python-telegram-bot` (v20+ async).
- **Polling**: Implements an asynchronous `Application` loop started via `start_polling()`.
- **Ingress (`_on_receive_update`)**: 
    - Intercepts raw `telegram.Update` objects.
    - Extracts `chat_id` and `text`.
    - Maps into a structured `Message` with `sender_id: telegram.chat.<chat_id>` and `target_id: system.receptionist`.
    - Publishes to the `MessageBus`.
- **Egress (`send_reply`)**:
    - Subscribes to the wildcard topic `telegram.chat.*` via its parent `SystemHandler`.
    - When a message for a specific chat ID (e.g., `telegram.chat.12345`) arrives, the callback parses the ID from the topic string.
    - Executes `bot.send_message()` to deliver the AI response to the real user.


---

### 4. `AgentLoader` (Dynamic Bootstrapper)
The `AgentLoader` is responsible for parsing declarative YAML manifests and programmatically populating the `MessageBus` registry with functional `Agent` subscribers.

**Reflection & Registry Mapping:**
- It utilizes the `AGENT_REGISTRY` mapping located in `src/agents/__init__.py`.
- This decouples the YAML configuration from physical class names, allowing for dynamic hot-swapping of agent logic without changing the core bootloader.

**Parsing Logic:**
1.  **Read & Parse**: Loads `config/agents.yaml`.
2.  **Schema Transformation**: Translates internal YAML fields (e.g., `model_provider`) into structured logic dictionaries (`provider_type`) expected by the `Agent` and `LLMProvider` factory.
3.  **Instantiation**: Loops through all departments, instantiating each active `Agent` and passing the singleton `MessageBus` reference.
4.  **Auto-Registration**: As each `Agent` is instantiated, its constructor automatically executes `bus.register(...)`, making them instantly reachable.

---

## Infrastructure as Code: Static Configuration Schema

Agents are instantiated dynamically at boot time by parsing declarative YAML manifests (`config/agents.yaml`):

```yaml
departments:
  - name: Engineering
    agents:
      - name: Senior_Dev
        role: Primary Software Architect
        agent_type: default     # Maps to Agent class via Registry
        model_provider: openai  # Passed to LLMProvider Factory
        model_name: gpt-4o
        temperature: 0.2
        system_prompt: |
          You are a principal engineer in charge of writing Python code.
```


This ensures the "Company" structure remains purely static while binding decoupled Agent subscriber logic securely to the central loop.

---

## The Abstract Provider Interface

The `LLMProvider` interface forces standard generation schemas for various model backends mapping a target YAML agent's `model_provider` to a standard coroutine class:
- **Gemini:** Re-maps `google-genai` async structures.
- **OpenAI:** Utilizes the official `openai` Python package. 
  - **Environment Variables:** Requires `OPENAI_API_KEY` to be set securely.
  - **YAML Config Parity:** Maps `model_name` (e.g., `gpt-4o`, `gpt-4o-mini`) and `temperature` directly to the `client.chat.completions.create` kwargs.
- **Local (Ollama):** Fires isolated async calls avoiding thread blocking.
