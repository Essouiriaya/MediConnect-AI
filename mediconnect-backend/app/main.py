import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.database.init_db import init_db
from app.routers import auth, users, patients, doctors, appointments, chatbot, notifications, admin

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mediconnect")

app = FastAPI(
    title="MediConnect AI API",
    description="Plateforme de santé connectée avec assistant IA (RAG).",
    version="1.0.0",
)

for origin in settings.BACKEND_CORS_ORIGINS.split(","):
    pass
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.BACKEND_CORS_ORIGINS.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(patients.router)
app.include_router(doctors.router)
app.include_router(appointments.router)
app.include_router(chatbot.router)
app.include_router(notifications.router)
app.include_router(admin.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": settings.APP_NAME}


@app.on_event("startup")
def startup():
    init_db()
    if settings.AI_ENABLED:
        try:
            from app.ai.rag_service import ensure_ingested
            ensure_ingested()
        except Exception as exc:
            logger.warning("Ingestion IA impossible au démarrage: %s", exc)
