from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException
from app.models import Usage

def enforce_rpm(team, db: Session):
    now = datetime.now(timezone.utc)
    count = db.query(Usage).filter(Usage.team_id == team.id, Usage.created_at >= now.replace(second=0, microsecond=0)).count()
    if count >= team.rpm:
        raise HTTPException(429, detail={"error": "rate_limit_exceeded", "message": "Team RPM limit reached"})

def enforce_budget(team, db: Session):
    now = datetime.now(timezone.utc)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    spent = db.query(func.coalesce(func.sum(Usage.cost_inr), 0.0)).filter(
        Usage.team_id == team.id, Usage.created_at >= month_start
    ).scalar()
    if float(spent or 0) >= team.budget_inr:
        raise HTTPException(429, detail={"error": "budget_exceeded", "budget_inr": team.budget_inr, "spent_inr": float(spent or 0)})

def record_usage(db, team_id, provider, model, prompt_tokens, completion_tokens, cost_inr):
    db.add(Usage(team_id=team_id, provider=provider, model=model,
                 prompt_tokens=prompt_tokens, completion_tokens=completion_tokens, cost_inr=cost_inr))
    db.commit()
