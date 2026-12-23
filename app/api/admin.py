import json, secrets, hashlib
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db import get_db
from app.config import settings
from app.models import Team, ApiKey, Trace, Prompt
from app.security import generate_key, hash_key

router = APIRouter()

def require_hooks():
    if not settings.eval_hooks_enabled:
        raise HTTPException(404, "Not found")

@router.post("/api/eval/team")
def create_eval_team(body: dict | None = None, db: Session = Depends(get_db)):
    require_hooks()
    body = body or {}
    raw = generate_key(settings.api_key_prefix)
    team = Team(name=body.get("name", "evaluation-team"),
                rpm=int(body.get("rpm", settings.default_rpm)),
                budget_inr=float(body.get("budget_inr", settings.monthly_budget_default_inr)),
                blocked_topics=json.dumps(body.get("blocked_topics", [])),
                routing_policy=body.get("routing_policy", settings.default_provider_policy))
    db.add(team); db.flush()
    db.add(ApiKey(key_hash=hash_key(raw), prefix=raw[:16], team_id=team.id))
    db.commit()
    return {"api_key": raw}

@router.get("/api/eval/providers")
def get_providers():
    require_hooks()
    return {"providers": ["openai", "gemini"]}

@router.get("/api/admin/teams")
def list_teams(db: Session = Depends(get_db)):
    return [{"id": t.id, "name": t.name, "rpm": t.rpm, "budget_inr": t.budget_inr,
             "routing_policy": t.routing_policy} for t in db.query(Team).all()]

@router.get("/api/admin/dashboard")
def dashboard(db: Session = Depends(get_db)):
    rows = db.query(Trace).all()
    latencies = sorted([r.latency_ms for r in rows])
    def percentile(p):
        return latencies[min(int((len(latencies)-1)*p), len(latencies)-1)] if latencies else 0
    return {"requests": len(rows), "p50_latency_ms": percentile(.50),
            "p95_latency_ms": percentile(.95),
            "error_rate": 0 if not rows else sum(r.status != "success" for r in rows)/len(rows),
            "spend_inr": round(sum(r.cost_inr for r in rows), 4),
            "cache_hit_rate": 0, "fallback_count": sum(r.fallback for r in rows)}

@router.post("/api/prompts")
def create_prompt(body: dict, db: Session = Depends(get_db)):
    name, template = body.get("name"), body.get("template")
    if not name or not template:
        raise HTTPException(400, "name and template are required")
    version = (db.query(func.max(Prompt.version)).filter(Prompt.name == name).scalar() or 0) + 1
    p = Prompt(name=name, version=version, template=template, active=False)
    db.add(p); db.commit(); db.refresh(p)
    return {"id": p.id, "name": p.name, "version": p.version, "active": p.active}

@router.post("/api/prompts/{prompt_id}/promote")
def promote_prompt(prompt_id: int, db: Session = Depends(get_db)):
    p = db.query(Prompt).filter(Prompt.id == prompt_id).first()
    if not p: raise HTTPException(404, "Prompt not found")
    db.query(Prompt).filter(Prompt.name == p.name).update({"active": False})
    p.active = True; db.commit()
    return {"name": p.name, "version": p.version, "active": True}
