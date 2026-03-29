# HandsClaw Data Flow & Processing

This document explains the data architecture and how information is transformed within the HandsClaw system.

## 1. Data Flow Diagram (DFD)

The following DFD illustrates the path of a user interaction from ingestion to response.

```mermaid
graph TD
    User([External User])
    TgBot[Telegram Bot]
    Bus{{"MessageBus (Queue)"}}
    AgentHR["Agent: HR Rep"]
    AgentDev["Agent: Developer"]
    LLM_API[("LLM External API")]

    User -- "Sends Text" --> TgBot
    TgBot -- "Map Update to Message" --> Bus
    Bus -- "Lookup Topic" --> AgentHR
    Bus -- "Lookup Topic" --> AgentDev
    
    AgentHR -- "Extract Content" --> LLM_API
    LLM_API -- "Generate Reply" --> AgentHR
    
    AgentHR -- "Format Response Message" --> Bus
    Bus -- "Dispatch back to Bot" --> TgBot
    TgBot -- "Deliver Reply" --> User
```

## 2. Data Dictionary

Key data objects used throughout the HandsClaw runtime:

### a. `Message` Object (Core)
| Field | Purpose |
|---|---|
| `id` | Unique UUID for event tracking. |
| `sender_id` | Topic ID of the source entity. |
| `target_id` | Topic ID for routing (Mediator logic). |
| `content` | Raw data payload. |
| `metadata` | Telemetry (e.g., `session_id`, `reply_to`). |

### b. `AgentConfig` (Configuration)
| Field | Purpose |
|---|---|
| `name` | Human-readable agent identifier. |
| `role` | Description of agent persona (Prompt context). |
| `model_provider` | The LLM backend (e.g., `openai`). |
| `model_name` | The exact model ID (e.g., `gpt-4o`). |

## 3. ETL Pipeline Design (Future / RAG)

For more advanced knowledge retrieval (RAG), the system implements an ETL process:

- **E (Extract)**: Loading unstructured `.md` or `.pdf` files from the `workspace/` directory.
- **T (Transform)**: Chunking text into small overlapping windows and generating embeddings.
- **L (Load)**: Storing embeddings into a Vector Database (e.g., `ChromaDB` or `FAISS`).

*Note: The current iteration focuses on pure simulation; Vector DB support is in the roadmap.*
