
import logging
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.database.init_db import init_db
from app.routers import (
    auth,
    users,
    patients,
    doctors,
    appointments,
    chatbot,
    notifications,
    admin,
)


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mediconnect")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gère le démarrage et l'arrêt de l'application."""

    logger.info("Démarrage de %s...", settings.APP_NAME)

    # 1. Initialisation de la base de données.
    try:
        await run_in_threadpool(init_db)
        logger.info("Base de données initialisée.")
    except Exception:
        logger.exception("Échec de l'initialisation de la base de données.")
        raise

    # 2. Initialisation RAG en arrière-plan.
    if settings.AI_ENABLED:

        def initialize_rag():
            try:
                from app.ai.rag_service import ensure_ingested

                logger.info("Initialisation du système RAG en arrière-plan...")
                ensure_ingested()
                logger.info("Initialisation du système RAG terminée.")

            except Exception:
                logger.exception(
                    "Impossible d'initialiser le système RAG."
                )

        rag_thread = threading.Thread(
            target=initialize_rag,
            daemon=True,
            name="rag-initialization",
        )
        rag_thread.start()

    else:
        logger.info("Service IA désactivé.")

    logger.info("%s est démarré.", settings.APP_NAME)

    yield

    # 3. Arrêt de l'application.
    logger.info("Arrêt de %s.", settings.APP_NAME)


app = FastAPI(
    title="MediConnect AI API",
    description="Plateforme de santé connectée avec assistant IA (RAG).",
    version="1.0.0",
    lifespan=lifespan,
)


# Configuration CORS.
allowed_origins = [
    origin.strip()
    for origin in settings.BACKEND_CORS_ORIGINS.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Enregistrement des routes.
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
    """Vérifie que l'API est accessible."""

    return {
        "status": "ok",
        "service": settings.APP_NAME,
    }
