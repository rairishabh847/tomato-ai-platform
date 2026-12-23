import httpx
from app.config import settings
from app.providers.base import ProviderError

class GeminiProvider:
    name = "gemini"
    async def chat(self, payload):
        if not settings.gemini_api_key:
            raise ProviderError("GEMINI_API_KEY is not configured")
        model = settings.gemini_model
        contents = []
        for m in payload.get("messages", []):
            role = "model" if m.get("role") == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": str(m.get("content", ""))}]})
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            async with httpx.AsyncClient(timeout=35) as client:
                r = await client.post(url, params={"key": settings.gemini_api_key},
                    json={"contents": contents})
                r.raise_for_status()
                data = r.json()
            text = "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])
            usage = data.get("usageMetadata", {})
            return {"id": "gemini-" + str(data.get("modelVersion", model)),
                    "object": "chat.completion", "created": 0,
                    "model": model, "choices": [{"index": 0, "message": {"role": "assistant", "content": text},
                    "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": usage.get("promptTokenCount", 0),
                    "completion_tokens": usage.get("candidatesTokenCount", 0),
                    "total_tokens": usage.get("totalTokenCount", 0)}}
        except Exception as exc:
            raise ProviderError(str(exc)) from exc
