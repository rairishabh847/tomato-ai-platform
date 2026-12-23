# Tomato AI Platform — Architecture and Design Notes

## 1. Purpose
Tomato centralizes LLM access for multiple product teams. It provides one OpenAI-compatible interface while enforcing team identity, policy, resilience, governance, usage controls and observability.

## 2. Logical services
1. **Gateway/data plane**: authenticates team keys, validates requests, applies guardrails, selects providers, invokes the provider and returns JSON/SSE.
2. **Control plane**: creates teams and keys, stores budgets/routing policies and manages prompt versions.
3. **Async workers**: consume trace events and run evaluation jobs. The included repository contains worker entry-point scaffolds; durable queue processing is a production completion item.
4. **Reference application**: refund-resolution workflow using mock orders and refund tools.

## 3. Request flow
Client → Authorization → team policy → RPM/budget check → blocked-topic check → PII redaction → cache lookup → route selection → provider adapter → fallback if needed → usage/trace persistence → response.

The production target is to move trace persistence off the synchronous request path using Redis Streams. The starter currently writes usage and traces synchronously to keep the demo inspectable.

## 4. Provider routing
Policies:
- `cheapest`: configured provider cost ranking.
- `fastest`: configured latency ranking.
- `best_quality`: configured quality ranking.
- `auto`: use the team's policy.

The ranking values in this starter are illustrative configuration, not measured truth. A production system should calculate rankings from verified pricing and rolling provider telemetry.

## 5. Resilience
A provider circuit breaker tracks failures. After the threshold, the circuit opens. After cooldown, a request may probe the provider (half-open). Success closes the circuit; failure reopens it. Per-request chaos injection excludes the named provider from the first attempt and tests fallback to the alternative.

## 6. Security and privacy
- Store only SHA-256 hashes of team API keys.
- Keep provider secrets in environment variables.
- Redact phone, email, Aadhaar-like and PAN-like values in message text before provider calls.
- Store only redacted prompt content in any future trace payload.
- Add encryption, key rotation, access controls and stronger PII detection before production.

## 7. Data model
- Team: RPM, monthly INR budget, blocked topics, routing policy.
- API key: hash, prefix, active flag, team reference.
- Usage: provider/model, prompt and completion tokens, cost estimate, timestamp.
- Trace: request ID, team, provider, latency, token usage, cost, cache/fallback/status.
- Prompt: name, version, template, active status.

## 8. Cache safety
The included cache is an exact-request in-memory cache, not semantic embedding cache. A production semantic cache must use team ID as a hard namespace and include model, prompt version, tool context, temperature and other output-affecting parameters in the cache key. It must use a similarity threshold, TTL, opt-out rules for dynamic/personalized requests and cache-hit telemetry. Never use cross-team matches.

## 9. Budgets and token accounting
Provider-returned token counts are recorded. Cost is an estimate from placeholder per-token rates in `app/api/chat.py`. Before a real competition submission, replace these rates with a timestamped pricing table and ensure currency conversion and provider-specific input/output pricing are correct. Enforce budget atomically to prevent concurrent overspend.

## 10. Known limitations to close before claiming full compliance
- Provider streaming is currently returned as SSE chunks after a non-streaming provider call; true upstream streaming is still needed.
- Gemini adapter currently supports text-only chat normalization; full tool-call translation needs implementation.
- Semantic cache uses exact in-memory keys; embeddings + pgvector are not implemented.
- JSON-schema response validation and automatic repair retry are not implemented.
- Trace writes are synchronous; Redis Streams worker is scaffolded, not wired.
- Evaluation endpoints/worker are scaffolds; implement dataset management and actual model/prompt comparisons.
- Refund demo currently runs deterministic tools; wire a real LLM tool-calling loop through the gateway.
- Cost numbers are placeholder estimates.
- RPM accounting based on usage records should be replaced with atomic Redis counters and should count requests even when a provider fails.

## 11. Scaling at 10x
Likely bottlenecks: provider quotas, gateway connection pools, Redis throughput, database write contention and queue backlog. Scale stateless gateway replicas horizontally; use bounded async HTTP clients; apply per-provider concurrency limits; use Redis atomic counters; move trace writes to a queue; partition traces by time/team; apply queue backpressure; cache only safe requests; and monitor p95/p99 latency and error budgets.
