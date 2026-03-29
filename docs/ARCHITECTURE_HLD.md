# HandsClaw High-Level Architecture (HLD)

## The Decoupled Organization Metaphor

The **HandsClaw** framework is designed not as a generic AI tool, but explicitly modeled after a traditional corporate organization. 

By treating the interactions among agents as a company, we achieve highly decoupled, concurrent problem-solving capabilities without complex orchestration scripts:

- **Company:** The overarching sandbox and runtime `CompanyBuilder` that initializes the system based on static configurations.
- **Department:** Functional groupings of agents (e.g., Sales, Engineering). Individual agents operate independently, but the `Department` structure logically limits their specific contexts. 
- **Agent:** The smallest operational unit—a "Worker." Each Agent possesses a strictly defined Prompt (their `role`) and acts asynchronously on tasks assigned to them.
- **MessageBus ("Virtual Office"):** The nervous system of the company entirely managing the routing.

---

## Architectural Soul: The Design Patterns

HandsClaw enforces a **Zero Direct Import Policy**. The Telegram `Bot.py` process must *never* import or instantiate `Agent.py`, and agents must *never* import each other. To facilitate this strict separation of concerns, the architecture relies heavily on three core design patterns:

### 1. The Mediator Pattern (`MessageBus`)
Traditional software often relies on tight coupling (Object A calls Object B). In HandsClaw, the `MessageBus` acts as the **Mediator**. It serves as the central hub; all system components interact *only* with the Mediator. This removes chaotic "many-to-many" dependencies, reducing the system to a clean "star topology" where modules are agnostic to the existence of others.

### 2. Pub/Sub (Publisher/Subscriber)
Since the `MessageBus` is simply a single wrapper around an `asyncio.Queue`, the system uses a **Publish/Subscribe** mechanism for communication. When the Telegram Bot receives user input, it acts as a "Publisher," packaging a `Message` and broadcasting it to the queue. Active modules (like an Agent) act as "Subscribers," continuously acting on messages that match their interests (topics). This design ensures maximum single-threaded asynchronous efficiency.

### 3. Service Registry
To bridge the Pub/Sub model into actual execution, the `MessageBus` embeds a **Registry Pattern**. Rather than agents polling the queue manually, the `MessageBus` maintains an internal dictionary (the Service Registry) mapping string identifiers (like `engineering.developer.001`) to asynchronous function **Callbacks**.

---

## The Message Lifecycle Flow

Every interaction native to the system strictly follows a 4-step execution flow:

1. **Publish to Queue:** The Ingress source (e.g., the Telegram Bot) publishes a new `Message` object to the standard `asyncio.Queue`.
2. **Mediator Dequeue:** The central `MessageBus` (the Mediator) actively monitors the queue. It picks up the `Message`.
3. **Registry Lookup:** The `MessageBus` inspects the `target_id` (the Topic) on the `Message`. It looks up this string inside its Service Registry.
4. **Callback Execution:** When a match is found, the Mediator fires the registered Subscriber's specific Callback, passing the `Message` asynchronously without halting the main event loop.

---

## Visual Architecture Definitions

### 1. Zero-Coupling Star Component Diagram

The following Component Diagram illustrates the strict Mediator and Pub/Sub mechanics. Notice how the `MessageBus` sits at the dead center, and absolutely no arrows stretch directly from the Handlers to the Agents.

```mermaid
flowchart TD
    %% Define components
    TgBot["Telegram Bot Interface<br><i>(Publisher)</i>"]
    Bus{{"MessageBus / Mediator<br><i>(asyncio.Queue & Registry)</i>"}}
    
    Router["SystemRouterAgent<br><i>(Receptionist)</i>"]
    AgentDev["Agent: Developer<br><i>(Subscriber)</i>"]
    AgentHR["Agent: HR Rep<br><i>(Subscriber)</i>"]
    HandleSys["System Handlers<br><i>(Subscriber)</i>"]
    API_LLM(("External APIs<br>OpenAI/Gemini"))

    %% Routing logic
    TgBot -- "Publishes Message" --> Bus
    
    Bus -. "Triggers Callback" .-> Router
    Router -- "Classifies Topic & Re-publishes" --> Bus
    
    Bus -. "Triggers Callback" .-> HandleSys
    Bus -. "Triggers Callback" .-> AgentDev
    Bus -. "Triggers Callback" .-> AgentHR
    
    AgentDev -- "Async API Req" --> API_LLM
    AgentDev -- "Publishes Reply" --> Bus
    AgentHR -- "Publishes Reply" --> Bus
    HandleSys -- "Publishes Response"  --> Bus
    
    Bus -. "Dispatch Egress" .-> TgBot
    
    %% Styling
    style Bus fill:#f9f,stroke:#333,stroke-width:2px
    style Router fill:#bbf,stroke:#333,stroke-width:2px
```


### 2. Asynchronous Dispatch Sequence 

A detailed breakdown of the execution flow using registries.

```mermaid
sequenceDiagram
    participant Bot as Telegram Bot
    participant Bus as MessageBus (Mediator)
    participant Reg as Service Registry
    participant Sub as Subscriber Agent
    
    Note over Sub,Reg: Initialization Phase
    Sub->>Reg: Register Callback ('sales.rep.X')
    
    Note over Bot,Bus: Runtime Phase
    Bot->>Bus: Enqueue Initial Message {target: 'sales.rep.X'}
    
    loop Async Event Loop
        Bus->>Bus: get() Message from Queue
        
        opt Safe Dispatch (Try/Except)
            Bus->>Reg: Lookup callback for 'sales.rep.X'
            Reg-->>Bus: Return reference: agent_execute()
            Bus->>Sub: Fire callback: agent_execute(Message)
        end
    end
    
    activate Sub
    Note over Sub: Agent processes context via LLM asynchronously
    Sub-->>Bus: Return / publish new Message object
    deactivate Sub
```
