from app.config import settings

# Relative demonstration costs; replace with a dated, verified pricing table.
PROVIDER_COST_INDEX = {"gemini": 1, "openai": 2}
PROVIDER_LATENCY_INDEX = {"gemini": 1, "openai": 2}
PROVIDER_QUALITY_INDEX = {"openai": 1, "gemini": 2}

def route(policy: str, available: list[str]) -> list[str]:
    if not available:
        return []
    policy = policy or settings.default_provider_policy
    scores = {
        "cheapest": PROVIDER_COST_INDEX,
        "fastest": PROVIDER_LATENCY_INDEX,
        "best_quality": PROVIDER_QUALITY_INDEX,
    }
    ranking = scores.get(policy, PROVIDER_COST_INDEX)
    return sorted(available, key=lambda p: ranking.get(p, 99))
