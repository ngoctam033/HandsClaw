from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
from datetime import datetime, timezone
import uuid

def generate_uuid() -> str:
    return str(uuid.uuid4())

class Message(BaseModel):
    id: str = Field(default_factory=generate_uuid, description="Unique identifier for the message")
    sender_id: str = Field(..., description="ID of the entity sending the message")
    target_id: str = Field(..., description="Routing topic or specific Agent ID to receive the message")
    content: str = Field(..., description="The main payload/text of the message")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional routing or contextual telemetry")
    
    class Config:
        frozen = True # Messages should be strictly immutable once placed on the bus
