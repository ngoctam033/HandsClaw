from typing import Dict, Any, Type
from src.providers.base_provider import LLMProvider
from src.providers.openai_provider import OpenAIProvider
from src.providers.gemini_provider import GeminiProvider
from src.providers.ollama_provider import OllamaProvider

class MockProvider(LLMProvider):
    """
    Mock implementation for non-AI agents or during initial testing.
    """
    async def generate(self, prompt: str) -> str:
        return f"[MOCK_PROVIDER] Response for: {prompt}"

def get_provider(name: str, config: Dict[str, Any]) -> LLMProvider:
    """
    Factory function to initialize the correct LLM Provider based on configuration.
    """
    provider_type = config.get("provider_type", "openai").lower()
    
    providers: Dict[str, Type[LLMProvider]] = {
        "openai": OpenAIProvider,
        "gemini": GeminiProvider,
        "ollama": OllamaProvider,
        "none": MockProvider
    }
    
    provider_class = providers.get(provider_type, MockProvider)
    
    # Extract provider-specific settings from config
    provider_config = config.get("provider_config", {})
    
    return provider_class(name=name, **provider_config)

