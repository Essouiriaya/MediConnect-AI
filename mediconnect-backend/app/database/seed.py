import logging
from datetime import date, time, timedelta

from app.core.security import hash_password
from app.database.connection import SessionLocal
from app.models.models import (
    Appointment, Availability, Clinic, DoctorProfile, PatientProfile,
    SecretaryProfile, Specialty, User,
)

logger = logging.getLogger("mediconnect")

SPECIALTIES = [
    "Médecine générale", "Cardiologie", "Dermatologie", "Pédiatrie",
    "Ophtalmologie", "Gynécologie", "ORL", "Neurologie", "Psychiatrie", "Dentisterie",
]

DOCTORS = [
    {
        "email": "dr.martin@mediconnect.ai", "password": "doctor123",
        "first_name": "Claire", "last_name": "Martin",
        "specialty": "Cardiologie", "city": "Paris",
        "bio": "Cardiologue, 15 ans d'expérience en cardiologie préventive.",
        "fee": 60,
    },
    {
        "email": "dr.benali@mediconnect.ai", "password": "doctor123",
        "first_name": "Yassine", "last_name": "Benali",
        "specialty": "Pédiatrie", "city": "Lyon",
        "bio": "Pédiatre, spécialisé en pédiatrie générale et suivi de l'enfant.",
        "fee": 50,
    },
    {
        "email": "dr.dubois@mediconnect.ai", "password": "doctor123",
        "first_name": "Sophie", "last_name": "Dubois",
        "specialty": "Dermatologie", "city": "Marseille",
        "bio": "Dermatologue, dermatologie médicale et chirurgicale.",
        "fee": 55,
    },
    {
        "email": "dr.girard@mediconnect.ai", "password": "doctor123",
        "first_name": "Paul", "last_name": "Girard",
        "specialty": "Médecine générale", "city": "Paris",
        "bio": "Médecin généraliste, médecine de famille et prévention.",
        "fee": 35,
    },
]

PATIENTS = [
    {"email": "patient@mediconnect.ai", "password": "patient123",
     "first_name": "Alice", "last_name": "Dupont"},
    {"email": "patient2@mediconnect.ai", "password": "patient123",
     "first_name": "Karim", "last_name": "Haddad"},
]


def run_seed():
    db = SessionLocal()
    try:
        if db.query(User).first():
            return

        specs = {}
        for name in SPECIALTIES:
            spec = Specialty(name=name, description=f"Consultations de {name.lower()}.")
            db.add(spec)
            specs[name] = spec
        db.flush()

        clinic = Clinic(name="Cabinet MediConnect", address="12 avenue de la Santé",
                        city="Paris", phone="0102030405")
        db.add(clinic)
        db.flush()

        admin = User(email="admin@mediconnect.ai",
                     hashed_password=hash_password("admin123"), role="ADMIN")
        db.add(admin)

        doctor_users = []
        for d in DOCTORS:
            u = User(email=d["email"], hashed_password=hash_password(d["password"]), role="DOCTOR")
            db.add(u)
            db.flush()
            prof = DoctorProfile(
                user_id=u.id, first_name=d["first_name"], last_name=d["last_name"],
                phone="0607080910", specialty_id=specs[d["specialty"]].id,
                clinic_id=clinic.id, city=d["city"], bio=d["bio"],
                consultation_fee=d["fee"],
            )
            db.add(prof)
            db.flush()
            doctor_users.append((u, prof))
            for day in range(5):  # lundi-vendredi 09:00-17:00
                db.add(Availability(doctor_id=prof.id, day_of_week=day,
                                    start_time=time(9, 0), end_time=time(17, 0)))

        patient_users = []
        for p in PATIENTS:
            u = User(email=p["email"], hashed_password=hash_password(p["password"]), role="PATIENT")
            db.add(u)
            db.flush()
            prof = PatientProfile(user_id=u.id, first_name=p["first_name"],
                                  last_name=p["last_name"], phone="0611223344")
            db.add(prof)
            db.flush()
            patient_users.append((u, prof))

        sec_user = User(email="secretaire@mediconnect.ai",
                        hashed_password=hash_password("secretary123"), role="SECRETARY")
        db.add(sec_user)
        db.flush()
        db.add(SecretaryProfile(user_id=sec_user.id, first_name="Nadia",
                                last_name="Perrot", phone="0655667788",
                                doctor_id=doctor_users[0][1].id))
        db.flush()

        today = date.today()
        for i, (u, prof) in enumerate(patient_users):
            d = today + timedelta(days=i + 1)
            if d.weekday() >= 5:
                d += timedelta(days=2)
            db.add(Appointment(
                doctor_id=doctor_users[0][1].id, patient_id=prof.id,
                appointment_date=d, start_time=time(9, 0), end_time=time(9, 30),
                reason="Consultation de suivi", status="PENDING",
            ))
            db.add(Appointment(
                doctor_id=doctor_users[3][1].id, patient_id=prof.id,
                appointment_date=d, start_time=time(10, 0), end_time=time(10, 30),
                reason="Bilan annuel", status="CONFIRMED",
            ))
        db.commit()
        logger.info("Données de démo créées.")
        logger.info("Comptes: admin@mediconnect.ai/admin123 | patient@mediconnect.ai/patient123 | "
                    "dr.martin@mediconnect.ai/doctor123 | secretaire@mediconnect.ai/secretary123")
    finally:
        db.close()
