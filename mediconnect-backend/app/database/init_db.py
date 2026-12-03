
import logging

from app.database.connection import Base, engine
from app.models import models  # noqa: F401

logger = logging.getLogger("mediconnect")


def init_db() -> None:
    """Initialise les tables et les données initiales."""

    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Tables de la base de données vérifiées.")

        from app.database.seed import run_seed

        run_seed()

        logger.info(
            "Base de données initialisée et données de démonstration vérifiées."
        )

    except Exception:
        logger.exception(
            "Échec de l'initialisation de la base de données."
        )
        raise
