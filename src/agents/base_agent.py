from abc import ABC, abstractmethod
import logging
from typing import Dict, Any
from src.core.base import BaseEntity
from src.core.bus import MessageBus
from src.models.message import Message
from src.providers.base_provider import LLMProvider
from src.providers.factory import get_provider

logger = logging.getLogger(__name__)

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
        
        # Initialize Provider
        self.provider = self._bind_provider()

        # Auto-subscribe to the MessageBus Registry
        self.bus.register(self.topic_id, self.execute)

    async def execute(self, message: Message) -> None:
        """
        The default asynchronous callback triggered by the MessageBus.
        Processes incoming payload, generates response via LLM, and publishes back.
        """
        logger.info(f"Agent [{self.name}] ({self.role}): Processing message from '{message.sender_id}'")
        logger.debug(f"Payload: {message.content[:50]}...")
        
        # 1. Trigger Generation
        response_text = await self.provider.generate(message.content)
        
        # 2. Create Response Message
        response_message = Message(
            sender_id=self.topic_id,
            target_id=message.sender_id,
            content=response_text,
            metadata={
                "reply_to": message.id,
                "agent_role": self.role
            }
        )
        
        # 3. Publish back to the Bus
        await self.bus.publish(response_message)
        logger.info(f"Agent [{self.name}]: Successfully published response to '{message.sender_id}'")

    def _bind_provider(self) -> LLMProvider:
        """
        Dynamically initializes the exact LLM Provider wrapper based on config.
        """
        return get_provider(name=f"{self.name}_provider", config=self.config)

