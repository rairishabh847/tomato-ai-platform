from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Tomato AI Platform"
    database_url: str = "sqlite:///./tomato.db"
    redis_url: str = "redis://localhost:6379/0"
    openai_api_key: str = ""
    gemini_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    gemini_model: str = "gemini-2.0-flash"
    default_provider_policy: str = "cheapest"
    eval_hooks_enabled: bool = True
    api_key_prefix: str = "tomato_"
    monthly_budget_default_inr: float = 500.0
    default_rpm: int = 60
    cache_ttl_seconds: int = 300
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
