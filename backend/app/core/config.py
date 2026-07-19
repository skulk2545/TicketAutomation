from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Intelligent Ticket Automation"
    API_V1_STR: str = "/api/v1"
    
    # DB configuration (default to sqlite for local dev simplicity if PG is not active)
    DATABASE_URL: str = "sqlite:///./ticket_auto.db"
    
    # JWT security configs
    SECRET_KEY: str = "SUPER_SECRET_ENTERPRISE_KEY_JWT_SIGNING_HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # OpenRouter / Gemini settings
    OPENROUTER_API_KEY: Optional[str] = None
    OPENROUTER_MODEL: str = "google/gemini-2.5-flash"
    
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

settings = Settings()
