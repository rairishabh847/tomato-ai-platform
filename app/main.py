from fastapi import FastAPI
from app.config import settings
from app.db import Base, engine
from app.api.chat import router as chat_router
from app.api.admin import router as admin_router
from app.api.agent import router as agent_router

Base.metadata.create_all(bind=engine)
app = FastAPI(title=settings.app_name, version="0.1.0",
              description="OpenAI-compatible multi-provider LLM gateway starter")
app.include_router(chat_router)
app.include_router(admin_router)
app.include_router(agent_router)

@app.get("/")
def root():
    return {"name": settings.app_name, "status": "running", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}
