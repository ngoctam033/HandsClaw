from src.providers.base_provider import LLMProvider

class OllamaProvider(LLMProvider):
    async def generate(self, prompt: str) -> str:
        # Fires isolated async calls to local Ollama API
        return f"[OLLAMA MOCK_RESPONSE] Processing prompt: {prompt}"
