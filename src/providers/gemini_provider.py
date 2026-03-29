from src.providers.base_provider import LLMProvider

class GeminiProvider(LLMProvider):
    async def generate(self, prompt: str) -> str:
        # Re-maps google-genai structured generation schemas
        return f"[GEMINI MOCK_RESPONSE] Processing prompt: {prompt}"
