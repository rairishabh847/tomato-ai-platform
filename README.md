<<<<<<< HEAD
# Tomato AI Platform — Hackathon Starter

A runnable, extensible LLM gateway reference implementation for the Tomato challenge.

## What works in this starter
- OpenAI-compatible `POST /v1/chat/completions`
- Bearer API-key authentication and team creation test hook
- Two provider adapters: OpenAI and Google Gemini (real API calls when keys are configured)
- `model: "auto"` team-policy routing
- Provider fallback and per-request `X-Tomato-Chaos: fail-provider=<name>` simulation
- Basic circuit breaker, request-per-minute enforcement, monthly INR budget guard
- PII redaction for phone/email/Aadhaar/PAN-like patterns before provider calls
- Blocked-topic policy
- PostgreSQL-ready SQLAlchemy persistence (SQLite default for easy local start)
- Redis-ready cache/rate-limit/queue configuration; local fallback implementations
- Prompt registry, evaluation-run endpoints, trace records, dashboard summary
- Refund demo agent with mock order tools
- Docker Compose for API + PostgreSQL + Redis

## Important scope note
This is a working hackathon foundation, not a certified production platform. The semantic cache is a conservative exact/normalized cache scaffold, not a vector-embedding semantic cache. Evaluation jobs and asynchronous trace delivery have lightweight implementations that should be upgraded before claiming full compliance. Provider pricing is configurable and estimates must not be represented as provider-billed actuals. Review and test all code before deployment.

## Quick start (Windows PowerShell)
1. Install Python 3.11+ and Git.
2. Extract the ZIP and open this folder in VS Code.
3. Create an environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   Copy-Item .env.example .env
   ```
4. Edit `.env` and add at least one provider key; add both for real failover.
5. Run:
   ```powershell
   uvicorn app.main:app --reload
   ```
6. Open `http://127.0.0.1:8000/docs`.

## Docker
```bash
docker compose up --build
```
API: `http://localhost:8000`; docs: `/docs`.

## Evaluator hooks
Enable with `EVAL_HOOKS_ENABLED=true`.
- `POST /api/eval/team` body: optional `rpm`, `budget_inr`, `blocked_topics`; response includes `api_key`.
- `GET /api/eval/providers` returns configured provider names.
- `POST /v1/chat/completions` accepts `Authorization: Bearer <key>`.
- `X-Tomato-Chaos: fail-provider=openai` forces that provider to fail for this request. Use provider names returned by `/api/eval/providers`.

## Example
```bash
curl http://localhost:8000/api/eval/team -X POST \
  -H "Content-Type: application/json" \
  -d '{"rpm":30,"budget_inr":500,"blocked_topics":[]}'
```
Copy the returned API key:
```bash
curl http://localhost:8000/v1/chat/completions -X POST \
  -H "Authorization: Bearer YOUR_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"auto","messages":[{"role":"user","content":"Hello"}]}'
```

## Project structure
- `app/main.py`: application and evaluator hooks
- `app/api/chat.py`: OpenAI-compatible gateway
- `app/providers/`: provider adapters
- `app/services/`: routing, guardrails, usage, cache, circuit breaker
- `app/models.py`: persistence models
- `app/agent/`: refund demo agent
- `app/workers/`: trace/evaluation worker scaffolds
- `tests/`: smoke tests

## Environment
See `.env.example`. Never commit real API keys. Rotate keys if exposed.

## Before submission checklist
- Configure both real provider keys and verify a real fallback.
- Implement/verify true SSE streaming and tool-call round trips for both providers.
- Replace scaffold cache with embedding + pgvector, team-isolated TTL and similarity threshold.
- Verify accurate provider token usage and INR pricing from current provider rate cards.
- Complete JSON-schema validation/repair retry and durable async trace queue.
- Deploy publicly, test evaluator hooks on the live URL, and record load-test results.
=======
# tomato-ai-platform
LLM Gateway Platform for AI Teams
>>>>>>> 84730809db3926e5891e12a8b2ee6f2959c0ad7a
