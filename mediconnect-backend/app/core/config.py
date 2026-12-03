
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    APP_NAME: str = "MediConnect AI"

    # Database
    DATABASE_URL: str = "postgresql+psycopg://mediconnect:password@postgres:5432/mediconnect"

    # Authentication
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    # CORS
    BACKEND_CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    # ChromaDB
    CHROMA_URL: str = "http://chromadb:8000"
    CHROMA_DIR: str = "./chroma_data"

    # AI
    AI_ENABLED: bool = True
    LLM_PROVIDER: str = "ollama"

    # Ollama
    OLLAMA_URL: str = "http://ollama:11434"
    OLLAMA_MODEL: str = "llama3.1"


settings = Settings()
