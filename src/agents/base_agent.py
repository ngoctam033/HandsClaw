from abc import ABC, abstractmethod
from typing import Dict, Any
from src.core.base import BaseEntity
from src.core.bus import MessageBus
from src.models.message import Message
from src.providers.base_provider import LLMProvider

class Agent(BaseEntity, ABC):
    """
    Abstract Subscriber representing a single Worker in the HandsClaw simulator.
    """
    def __init__(self, name: str, role: str, department: str, bus: MessageBus, config: Dict[str, Any]):
        super().__init__(name=name, role=role, department=department)
        self.role = role
        self.department = department
        self.config = config
        self.bus = bus
        self.topic_id = f"{department.lower()}.{name.lower()}"
        
        # Auto-subscribe to the MessageBus Registry
        self.bus.register(self.topic_id, self.execute)

    @abstractmethod
    async def execute(self, message: Message) -> None:
        """
        The mandated asynchronous callback triggered by the MessageBus.
        Must be implemented by concrete Agent classes.
        """
        pass

    def _bind_provider(self) -> LLMProvider:
        """
        Dynamically initializes the exact LLM Provider wrapper based on config.
        """
        # Logic to bind providers natively
        pass
