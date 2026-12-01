import logging

from app.database.connection import Base, engine
from app.models import models  # noqa: F401  (enregistre les modèles)

logger = logging.getLogger("mediconnect")


def init_db():
    Base.metadata.create_all(bind=engine)
    from app.database.seed import run_seed

    run_seed()
    logger.info("Base de données initialisée et données de démo vérifiées.")
