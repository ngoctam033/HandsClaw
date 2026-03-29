import os
import logging
from openai import AsyncOpenAI
from src.providers.base_provider import LLMProvider

logger = logging.getLogger(__name__)

class OpenAIProvider(LLMProvider):
    """
    Concrete implementation of the LLMProvider for OpenAI models.
    """
    def __init__(self, name: str, model_name: str = "gpt-4o", temperature: float = 0.2, **kwargs):
        super().__init__(name=name, **kwargs)
        self.model_name = model_name
        self.temperature = float(temperature)
        
        # Initialize official async client
        # Requires OPENAI_API_KEY environment variable
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            logger.warning(f"OpenAIProvider [{self.name}]: OPENAI_API_KEY not found in environment!")
        
        self.client = AsyncOpenAI(api_key=api_key)

    async def generate(self, prompt: str) -> str:
        """
        Asynchronously calls the OpenAI Completion API.
        """
        try:
            response = await self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=self.temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAIProvider [{self.name}] failed to generate text: {e}")
            return f"[ERROR: OpenAI generation failed - {e}]"
