# HandsClaw Interface Contracts

## Data Standards and The Universal `Message` Schema

Because HandsClaw enforces a **zero-direct-import policy** emphasizing a decoupled **Pub/Sub** and **Mediator Pattern**, all components are agnostic of one another. All communication must flow strictly formatted through the single `asyncio.Queue` (the `MessageBus`). 

Below is the standard representation of an immutable event required to seamlessly traverse the HandsClaw system bus without failing schema validations:

```json
{
  "id": "e8a2b1c4-90a6-4f71-a48a-637dcabcdef0",
  "sender_id": "telegram.sys.bot",
  "target_id": "engineering.developer.senior",
  "content": "Please review the latest commit for memory leaks.",
  "metadata": {
    "timestamp": "2026-03-28T10:00:00Z",
    "priority": "high",
    "session_id": "session_001_A",
    "reply_to_message_id": null
  }
}
```

### Breakdown of Contract Fields:

1. **`id`**: A uniquely generated identifier (e.g., UUID4) tracking each distinct event on the bus.
2. **`sender_id`**: The entity publishing the event. Typically a System Handler (like the Telegram Listener) or another specific active Agent.
3. **`target_id` (The Topic)**: The critical string used by the `MessageBus` Service Registry to discover the designated callback during dequeuing. 
4. **`content`**: The absolute string task payload.
5. **`metadata`**: Extensible non-payload routing telemetry data mapping properties like priority or sequential sessions.

---

## Registry Routing Standards & the Callback Signature

The core mechanic making HandsClaw operate as an efficient "Company" is the centralized Registry mapping `target_id` values to individual component functionality asynchronously. 

### 1. Subscription Topics Convention

To prevent infinite loops or unhandled `Messages` trapped in the queue, HandsClaw implements a strict Naming Convention for target topics. Rather than relying on rigid object pointers, **Namespaces** establish functional hierarchy.

Standard dot-notation format:
`<department>.<role>.<id>`

- `engineering.developer.senior` (Routes exclusively to one specific developer agent)
- `engineering.*` (A wildcard alias enabling entire Department Handlers to pick up broad messages)
- `telegram.system.alert` (Routes out towards external system handlers communicating via API)

### 2. The Required Asynchronous Callback Signature

When an instance (like an Agent or specialized Router) calls `bus.register(topic, callback)`, it promises to adhere to the framework's universal execution contract.

The `MessageBus` guarantees that any queued `Message` matching the `target_id` topic will forcefully execute the registered callback using this predefined signature:

```python
async def handle(message: Message) -> None:
```

*Note: In Agent base classes, this method may be wrapped or aliased (e.g., `async def execute(self, message: Message)`), but its signature signature properties must strictly abide by parsing just the data object and asynchronously processing without returning `Any` values.*

### 3. Agent Execution & Callback Chain

1.  **Subscription**: Upon initialization, an `Agent` registers its `topic_id` (e.g., `hr.recruiter.senior`) to the `MessageBus`.
2.  **Dispatch**: The `MessageBus` discovers a topic match and executes `await TargetAgent.execute(message)`.
3.  **Processing**:
    -   The Agent evaluates `message.content`.
    -   The Agent calls its designated `LLMProvider` (dynamic binding based on config).
    -   The Provider performs asynchronous generation.
4.  **Response Loop**:
    -   Upon generation completion, the Agent creates a response `Message`.
    -   The `sender_id` of the response is set to the Agent's `topic_id`.
    -   The `target_id` of the response is set to the original `message.sender_id`.
    -   The agent simple calls `await self.bus.publish(new_message)`.

### 4. Message Flow Visualized

```mermaid
sequenceDiagram
    participant B as MessageBus
    participant A as Agent (Base/Concrete)
    participant P as LLMProvider (OpenAI/Gemini/etc)

    B->>A: execute(Message{content, sender_id: 'user.123'})
    Note over A: Processing payload...
    A->>P: generate(prompt)
    P-->>A: returns 'Hello response!'
    A->>B: publish(Message{content: 'Hello response!', target_id: 'user.123'})
    Note over B: Dispatches back to original sender
```

