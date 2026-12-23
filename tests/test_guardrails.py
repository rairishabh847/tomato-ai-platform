from app.services.guardrails import redact_text

def test_redacts_phone_and_email():
    value = redact_text("Call 9876543210 or mail a@b.com")
    assert "9876543210" not in value
    assert "a@b.com" not in value
