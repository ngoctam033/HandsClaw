# HandsClaw Interface & Integration

This document outlines how the various decoupled components "handshake" and coordinate within the HandsClaw simulator.

## 1. Message Bus "Internal API"

Because HandsClaw follows a **Mediator Pattern**, there is no "REST API" for internal communication. Instead, components interact via the `MessageBus` Service Registry.

### Topic Registration
Standard dot-notation format is required for all topic IDs:
`<department>.<role>.<id>`

Example: `hr.recruiter.senior`

### Callback Signature
Every subscriber registering to the bus must implement the following async signature:
```python
async def callback(message: Message) -> None:
```

## 2. Message Format (Contract)

The framework uses a strict JSON-serializable `Message` object for all data exchange.

| Field | Type | Description |
|---|---|---|
| `id` | `UUID4` | Unique event identifier. |
| `sender_id` | `String` | Topic ID of the source (e.g., `telegram.bot`). |
| `target_id` | `String` | Target Topic ID (e.g., `engineering.dev`). |
| `content` | `String` | The raw text/payload to be processed. |
| `metadata` | `Dict` | Telemetry (timestamps, priorities, etc.). |

## 3. Integration Flow (Handshake)

The following diagram shows the sequential integration between an external boundary (Handler) and an internal processor (Agent).

```mermaid
sequenceDiagram
    participant H as System Handler
    participant B as MessageBus
    participant A as Subscriber Agent

    Note over H,A: Bootstrap: Agent registers topic 'eng.dev'
    A->>B: register('eng.dev', execute)
    
    Note over H,B: Integration flow starts
    H->>B: publish(Message{target_id: 'eng.dev'})
    B->>B: Dequeue & Lookup
    B->>A: trigger execute(message)
    
    A->>A: LLM Generation
    A->>B: publish(Message{target_id: 'handler.id'})
    B->>H: Egress response
```

---

## 4. API Documentation (Future/External)

While internal communication is Pub/Sub, future external integrations (e.g., a Dashboard) will expose REST Endpoints:

- `POST /v1/bus/publish`: Manually inject a message.
- `GET /v1/bus/registry`: List all active subscribers.
- `GET /v1/bus/queue/stats`: Monitor backlog.
