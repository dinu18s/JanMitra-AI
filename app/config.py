from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
PDF_DIR = DATA_DIR / "generated_pdfs"


class Settings(BaseSettings):
    APP_NAME: str = "JanMitra AI"
    APP_ENV: str = "development"
    SECRET_KEY: str = "dev-secret-key-change-in-production-janmitra-ai-2026"
    FIELD_ENCRYPTION_KEY: str = ""
    DATABASE_URL: str = f"sqlite:///{(DATA_DIR / 'ai_for_citizen.db').as_posix()}"
    LLM_PROVIDER: str = "local"
    LLM_API_KEY: str = ""
    LLM_MODEL: str = "gemini-2.0-flash"
    CORS_ORIGINS: str = "https://dinu18s.github.io,http://127.0.0.1:8000,http://localhost:8000"
    ADMIN_BOOTSTRAP_EMAIL: str = "admin@janmitra.local"
    ADMIN_BOOTSTRAP_PASSWORD: str = ""
    RATE_LIMIT_PER_MIN: int = 60
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()

# Ensure runtime directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
PDF_DIR.mkdir(parents=True, exist_ok=True)
