ORDERS = {
    "ORD1001": {"customer": "Asha", "amount_inr": 1499, "status": "delivered", "days_since_delivery": 3},
    "ORD1002": {"customer": "Rahul", "amount_inr": 799, "status": "delivered", "days_since_delivery": 18},
}
REFUNDS = []

def get_order_details(order_id):
    return ORDERS.get(order_id, {"error": "order_not_found"})

def check_refund_eligibility(order_id):
    order = ORDERS.get(order_id)
    if not order: return {"eligible": False, "reason": "Order not found"}
    eligible = order["status"] == "delivered" and order["days_since_delivery"] <= 7
    return {"eligible": eligible, "reason": "Within 7-day policy" if eligible else "Outside 7-day policy"}

def calculate_refund_amount(order_id):
    order = ORDERS.get(order_id)
    return {"amount_inr": order["amount_inr"]} if order else {"error": "order_not_found"}

def create_refund_request(order_id, confirmed=False):
    if not confirmed:
        return {"created": False, "message": "Customer confirmation required"}
    eligibility = check_refund_eligibility(order_id)
    if not eligibility["eligible"]:
        return {"created": False, "message": eligibility["reason"]}
    record = {"refund_id": f"RF{len(REFUNDS)+1:04d}", "order_id": order_id,
              "amount_inr": calculate_refund_amount(order_id)["amount_inr"]}
    REFUNDS.append(record)
    return {"created": True, **record}
