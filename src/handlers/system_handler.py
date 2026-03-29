from src.core.base import BaseEntity
from src.core.bus import MessageBus
from src.models.message import Message
from abc import ABC, abstractmethod

class SystemHandler(BaseEntity, ABC):
    """
    Abstract base defining components communicating with outside scopes (APIs, CLIs).
    Mandates pub/sub subscription mapping.
    """
    def __init__(self, name: str, bus: MessageBus, topic_id: str):
        super().__init__(name=name)
        self.bus = bus
        self.topic_id = topic_id
        
        # Subscribe Handler logic to Bus Registry
        self.bus.register(self.topic_id, self.route_traffic)

    @abstractmethod
    async def route_traffic(self, message: Message) -> None:
        """
        Callback mapped directly into the Mediator loops. Overridden by concrete Handlers.
        """
        pass
