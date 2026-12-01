import os
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["AI_ENABLED"] = "false"
os.environ["LLM_PROVIDER"] = "none"

from app.core.config import settings
settings.AI_ENABLED = False
settings.LLM_PROVIDER = "none"

from app.database.connection import Base, SessionLocal
from app.main import app
from app.core.dependencies import get_db
from app.core.security import hash_password
from app.models.models import (
    Availability, DoctorProfile, PatientProfile, Specialty, User,
)
from datetime import time


@pytest.fixture(scope="session")
def db_engine():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False},
                           poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db(db_engine):
    connection = db_engine.connect()
    transaction = connection.begin()
    session = sessionmaker(bind=connection)()
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="session")
def seeded(db_engine):
    connection = db_engine.connect()
    session = sessionmaker(bind=connection)()
    spec = Specialty(name="Cardiologie")
    session.add(spec)
    session.flush()
    admin = User(email="admin@test.ai", hashed_password=hash_password("admin123"), role="ADMIN")
    doc_user = User(email="dr@test.ai", hashed_password=hash_password("doctor123"), role="DOCTOR")
    pat_user = User(email="pat@test.ai", hashed_password=hash_password("patient123"), role="PATIENT")
    session.add_all([admin, doc_user, pat_user])
    session.flush()
    doc = DoctorProfile(user_id=doc_user.id, first_name="Claire", last_name="Martin",
                        specialty_id=spec.id, city="Paris", consultation_fee=50)
    session.add(doc)
    session.flush()
    session.add(PatientProfile(user_id=pat_user.id, first_name="Alice", last_name="Dupont"))
    for day in range(5):
        session.add(Availability(doctor_id=doc.id, day_of_week=day,
                                 start_time=time(9, 0), end_time=time(12, 0)))
    session.commit()
    connection.close()
    return {"doctor_id": doc.id, "admin_id": admin.id,
            "doctor_user_id": doc_user.id, "patient_user_id": pat_user.id}


@pytest.fixture()
def client(db_engine, seeded):
    def override_get_db():
        connection = db_engine.connect()
        transaction = connection.begin()
        session = sessionmaker(bind=connection)()
        yield session
        session.close()
        transaction.rollback()
        connection.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def auth_headers(client, email, password):
    response = client.post("/api/auth/login", data={"username": email, "password": password})
    assert response.status_code == 200, response.text
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
