from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "MediConnect AI"
    DATABASE_URL: str = "postgresql+psycopg://mediconnect:password@localhost:5432/mediconnect"
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    BACKEND_CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    CHROMA_URL: str = ""          # ex: http://chromadb:8001 ; vide = stockage local
    CHROMA_DIR: str = "./chroma_data"

    AI_ENABLED: bool = True
    LLM_PROVIDER: str = "ollama"  # ollama | openai | none
    OLLAMA_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.1"
    OPENAI_API_KEY: str = ""


settings = Settings()
