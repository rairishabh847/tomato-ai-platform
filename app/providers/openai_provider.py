import httpx
from app.config import settings
from app.providers.base import ProviderError

class OpenAIProvider:
    name = "openai"
    async def chat(self, payload):
        if not settings.openai_api_key:
            raise ProviderError("OPENAI_API_KEY is not configured")
        body = dict(payload)
        body["model"] = settings.openai_model if body.get("model") == "auto" else body.get("model", settings.openai_model)
        body["stream"] = False
        try:
            async with httpx.AsyncClient(timeout=35) as client:
                r = await client.post("https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                    json=body)
                r.raise_for_status()
                return r.json()
        except Exception as exc:
            raise ProviderError(str(exc)) from exc
