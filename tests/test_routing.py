from app.services.routing import route

def test_cheapest_prefers_gemini():
    assert route("cheapest", ["openai", "gemini"])[0] == "gemini"
