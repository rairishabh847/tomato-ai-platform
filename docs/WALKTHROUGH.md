# 20-Minute Evaluator Walkthrough

## 0–2 min: Problem and architecture
Explain that Tomato provides one OpenAI-compatible gateway for multiple product teams. Show data plane, control plane, provider adapters and async-worker target.

## 2–5 min: Gateway
Create a team using `POST /api/eval/team`. Use the returned key to call `POST /v1/chat/completions`. Explain the Bearer key and provider abstraction.

## 5–8 min: Routing and resilience
Show `/api/eval/providers`. Configure both provider API keys. Send a request with `X-Tomato-Chaos: fail-provider=openai`; confirm the response metadata identifies Gemini as the provider. Explain circuit breaker states.

## 8–10 min: Budgets
Create a team with a low RPM or budget. Send requests until the gateway returns HTTP 429. Explain that the starter accounting is basic and should be upgraded to atomic Redis enforcement.

## 10–12 min: Guardrails and cache
Send sample phone/email text and inspect the provider-side redacted prompt only in a safe test environment. Show repeated request cache behavior. Be transparent that the included cache is exact-key, not embedding-based semantic cache.

## 12–14 min: Prompt registry
Create a prompt version using `/api/prompts`, then promote it using `/api/prompts/{id}/promote`. Explain how active prompt version can change without deploying code.

## 14–16 min: Observability
Open `/api/admin/dashboard` and explain trace fields, p50/p95, spend and fallback. Explain the intended Redis Streams async trace pipeline and what remains to productionize.

## 16–18 min: Refund workflow
Call `POST /api/agent/refund` with `ORD1001`. First request asks for confirmation. Repeat with `customer_confirmed=true` to create a mock refund. Explain that the LLM tool loop still needs to be connected through the gateway for full compliance.

## 18–20 min: Engineering and scaling
Discuss hot-path boundaries, circuit breaker, cache isolation, 10x scaling, provider quotas and queue backpressure. Do not claim unimplemented features or fabricated benchmark numbers.
