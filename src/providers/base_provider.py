from abc import ABC, abstractmethod
from src.core.base import BaseEntity

class LLMProvider(BaseEntity, ABC):
    """
    Interface forcing a standard generation schema for all model backends.
    Allows isolated API generation separate from business routing.
    """
    def __init__(self, name: str, **kwargs):
        super().__init__(name=name, **kwargs)
        
    @abstractmethod
    async def generate(self, prompt: str) -> str:
        """
        Async call to generate a response from the provider's remote or local API.
        """
        pass
