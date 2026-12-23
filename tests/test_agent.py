from app.agent.agent import resolve_refund

def test_refund_requires_confirmation():
    result = resolve_refund("ORD1001")
    assert result["eligible"] is True
    assert result["message"].startswith("Please confirm")

def test_old_order_not_eligible():
    result = resolve_refund("ORD1002")
    assert result["eligible"] is False
