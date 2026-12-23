from fastapi import APIRouter
from pydantic import BaseModel
from app.agent.agent import resolve_refund

router = APIRouter()
class RefundRequest(BaseModel):
    order_id: str
    customer_confirmed: bool = False

@router.post("/api/agent/refund")
def refund(req: RefundRequest):
    # Deterministic tool workflow demo. For full requirement, connect the agent's model/tool loop
    # to /v1/chat/completions using the team's Tomato API key.
    return resolve_refund(req.order_id, req.customer_confirmed)
