import json, time, uuid, hashlib
from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.db import get_db
from app.security import authenticate
from app.models import Team, Trace
from app.providers.openai_provider import OpenAIProvider
from app.providers.gemini_provider import GeminiProvider
from app.providers.base import ProviderError
from app.services.routing import route
from app.services.circuit_breaker import breaker
from app.services.guardrails import sanitize_messages, enforce_blocked_topics
from app.services.accounting import enforce_rpm, enforce_budget, record_usage
from app.services.cache import get_cache, set_cache
from app.config import settings

router = APIRouter()
providers = {"openai": OpenAIProvider(), "gemini": GeminiProvider()}

def estimate_cost_inr(provider, prompt_tokens, completion_tokens):
    # Illustrative placeholder rates only; update from provider pricing before relying on costs.
    rate = 0.00002 if provider == "gemini" else 0.00008
    return round((prompt_tokens + completion_tokens) * rate, 6)

@router.post("/v1/chat/completions")
async def chat_completions(payload: dict, chaos: str | None = Header(default=None, alias="X-Tomato-Chaos"),
                           team: Team = Depends(authenticate), db: Session = Depends(get_db)):
    if not isinstance(payload.get("messages"), list) or not payload["messages"]:
        raise HTTPException(400, "messages must be a non-empty array")
    enforce_rpm(team, db)
    enforce_budget(team, db)
    enforce_blocked_topics(payload["messages"], team.blocked_topics)

    messages = sanitize_messages(payload["messages"])
    safe_payload = dict(payload)
    safe_payload["messages"] = messages
    model = payload.get("model", "auto")
    cache_material = json.dumps({"team": team.id, "model": model, "messages": messages}, sort_keys=True)
    cache_key = hashlib.sha256(cache_material.encode()).hexdigest()
    if not payload.get("stream") and not payload.get("tools"):
        cached = get_cache(cache_key)
        if cached:
            return cached

    configured = [name for name, obj in providers.items()
                  if (name == "openai" and settings.openai_api_key) or (name == "gemini" and settings.gemini_api_key)]
    # Include configured provider names for local testability; unconfigured providers fail and fallback.
    candidates = route(team.routing_policy, list(providers.keys()))
    if chaos and chaos.startswith("fail-provider="):
        failed = chaos.split("=", 1)[1].strip()
        candidates = [p for p in candidates if p != failed] + ([failed] if failed in providers else [])
    request_id = str(uuid.uuid4())
    started = time.perf_counter()
    last_error = None
    chosen = None
    result = None
    fallback_used = False
    for index, name in enumerate(candidates):
        if chaos == f"fail-provider={name}":
            breaker.failure(name)
            last_error = f"Chaos forced failure for {name}"
            continue
        if not breaker.available(name):
            last_error = f"Circuit open for {name}"
            continue
        try:
            provider_payload = dict(safe_payload)
            if model == "auto":
                provider_payload["model"] = "auto"
            result = await providers[name].chat(provider_payload)
            breaker.success(name)
            chosen = name
            fallback_used = index > 0 or bool(chaos)
            break
        except ProviderError as exc:
            breaker.failure(name)
            last_error = str(exc)
    if result is None:
        raise HTTPException(503, detail={"error": "all_providers_failed", "message": last_error or "No provider available"})
    elapsed = int((time.perf_counter() - started) * 1000)
    usage = result.get("usage", {})
    pt, ct = int(usage.get("prompt_tokens", 0)), int(usage.get("completion_tokens", 0))
    cost = estimate_cost_inr(chosen, pt, ct)
    record_usage(db, team.id, chosen, result.get("model", model), pt, ct, cost)
    db.add(Trace(request_id=request_id, team_id=team.id, provider=chosen,
                 model=result.get("model", model), latency_ms=elapsed, prompt_tokens=pt,
                 completion_tokens=ct, cost_inr=cost, cache_hit=False,
                 fallback=fallback_used, status="success"))
    db.commit()
    result.setdefault("id", request_id)
    result["tomato"] = {"request_id": request_id, "provider": chosen,
                        "latency_ms": elapsed, "fallback": fallback_used, "cost_inr_estimate": cost}
    if not payload.get("stream") and not payload.get("tools"):
        set_cache(cache_key, result, settings.cache_ttl_seconds)
    if payload.get("stream"):
        async def event_stream():
            content = result["choices"][0]["message"].get("content", "")
            # SSE-compatible chunks. Provider-side streaming can be added per adapter.
            chunk = {"id": request_id, "object": "chat.completion.chunk", "choices":
                     [{"index": 0, "delta": {"role": "assistant", "content": content}, "finish_reason": None}]}
            yield "data: " + json.dumps(chunk) + "\n\n"
            yield "data: [DONE]\n\n"
        return StreamingResponse(event_stream(), media_type="text/event-stream")
    return result
