from app.agent.tools import get_order_details, check_refund_eligibility, calculate_refund_amount, create_refund_request

def resolve_refund(order_id: str, customer_confirmed: bool = False):
    order = get_order_details(order_id)
    if "error" in order: return order
    eligibility = check_refund_eligibility(order_id)
    if not eligibility["eligible"]: return {"order": order, **eligibility}
    amount = calculate_refund_amount(order_id)
    if not customer_confirmed:
        return {"order": order, "eligible": True, **amount,
                "message": "Please confirm before I create the refund."}
    result = create_refund_request(order_id, confirmed=True)
    return {"order": order, **result}
