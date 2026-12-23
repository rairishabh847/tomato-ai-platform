import hashlib, secrets
from fastapi import Header, HTTPException, Depends
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import ApiKey

def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()

def generate_key(prefix: str) -> str:
    return prefix + secrets.token_urlsafe(32)

def authenticate(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Missing Bearer API key")
    raw = authorization.split(" ", 1)[1].strip()
    record = db.query(ApiKey).filter(ApiKey.key_hash == hash_key(raw), ApiKey.active == True).first()
    if not record:
        raise HTTPException(401, "Invalid API key")
    return record.team
