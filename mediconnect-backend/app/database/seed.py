
import logging
from datetime import date, time, timedelta

from app.core.security import hash_password
from app.database.connection import SessionLocal
from app.models.models import (
    Appointment,
    Availability,
    Clinic,
    DoctorProfile,
    PatientProfile,
    SecretaryProfile,
    Specialty,
    User,
)

logger = logging.getLogger("mediconnect")


SPECIALTIES = [
    "Médecine générale",
    "Cardiologie",
    "Dermatologie",
    "Pédiatrie",
    "Ophtalmologie",
    "Gynécologie",
    "ORL",
    "Neurologie",
    "Psychiatrie",
    "Dentisterie",
]


# Garde ici exactement ta liste DOCTORS actuelle (les 32 profils).
DOCTORS = [
    {
        "email": "dr.martin@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Claire",
        "last_name": "Martin",
        "specialty": "Cardiologie",
        "city": "Paris",
        "bio": "Cardiologue, 15 ans d'expérience en cardiologie préventive.",
        "fee": 60,
    },
    {
        "email": "dr.benali@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Yassine",
        "last_name": "Benali",
        "specialty": "Pédiatrie",
        "city": "Lyon",
        "bio": "Pédiatre, spécialisé en pédiatrie générale et suivi de l'enfant.",
        "fee": 50,
    },
    {
        "email": "dr.dubois@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Sophie",
        "last_name": "Dubois",
        "specialty": "Dermatologie",
        "city": "Marseille",
        "bio": "Dermatologue, dermatologie médicale et chirurgicale.",
        "fee": 55,
    },
    {
        "email": "dr.girard@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Paul",
        "last_name": "Girard",
        "specialty": "Médecine générale",
        "city": "Paris",
        "bio": "Médecin généraliste, médecine de famille et prévention.",
        "fee": 35,
    },
    {
        "email": "demo.doctor01@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Abdellatif",
        "last_name": "Melhaoui",
        "specialty": "Cardiologie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en cardiologie à Oujda.",
        "fee": 0,
        "phone": "0536703550",
    },
    {
        "email": "demo.doctor02@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Ihssan El Alami",
        "last_name": "El Sabeh",
        "specialty": "Cardiologie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en cardiologie à Oujda.",
        "fee": 0,
        "phone": "0536682168",
    },
    {
        "email": "demo.doctor03@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Mohamed",
        "last_name": "Benomar",
        "specialty": "Cardiologie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en cardiologie à Oujda.",
        "fee": 0,
        "phone": "0536685464",
    },
    {
        "email": "demo.doctor04@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Sanae",
        "last_name": "Agharbi",
        "specialty": "Cardiologie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en cardiologie à Oujda.",
        "fee": 0,
        "phone": "0536709191",
    },
    {
        "email": "demo.doctor05@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Ahmed",
        "last_name": "Bouabdella",
        "specialty": "Cardiologie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en cardiologie à Oujda.",
        "fee": 0,
        "phone": "0536700800",
    },
    {
        "email": "demo.doctor06@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Ahmed",
        "last_name": "Salhi",
        "specialty": "Cardiologie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en cardiologie à Oujda.",
        "fee": 0,
        "phone": "0536684433",
    },
    {
        "email": "demo.doctor07@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Amar",
        "last_name": "Bechrouri",
        "specialty": "Cardiologie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en cardiologie à Oujda.",
        "fee": 0,
        "phone": "0536704271",
    },
    {
        "email": "demo.doctor08@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Amine",
        "last_name": "Ghalem",
        "specialty": "Cardiologie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en cardiologie à Oujda.",
        "fee": 0,
        "phone": "0668924994",
    },
    {
        "email": "demo.doctor09@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Fadoua",
        "last_name": "Mouedder",
        "specialty": "Cardiologie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en cardiologie à Oujda.",
        "fee": 0,
        "phone": "0674706215",
    },
    {
        "email": "demo.doctor10@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Hassan",
        "last_name": "Drissi Kamili",
        "specialty": "Cardiologie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en cardiologie à Oujda.",
        "fee": 0,
        "phone": "0536708760",
    },
    {
        "email": "demo.doctor11@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Kenza",
        "last_name": "Boubel",
        "specialty": "Cardiologie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en cardiologie à Oujda.",
        "fee": 0,
        "phone": "0536682705",
    },
    {
        "email": "demo.doctor12@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Mohammed",
        "last_name": "Faraj",
        "specialty": "Cardiologie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en cardiologie à Oujda.",
        "fee": 0,
        "phone": "0536682705",
    },
    {
        "email": "demo.doctor13@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Sara",
        "last_name": "Kadiri",
        "specialty": "Cardiologie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en cardiologie à Oujda.",
        "fee": 0,
        "phone": "0536684688",
    },
    {
        "email": "demo.doctor14@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Youssef",
        "last_name": "Derraz",
        "specialty": "Cardiologie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en cardiologie à Oujda.",
        "fee": 0,
        "phone": "0536707004",
    },
    {
        "email": "demo.doctor15@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Imane",
        "last_name": "Agouni",
        "specialty": "Pédiatrie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en pédiatrie à Oujda.",
        "fee": 0,
        "phone": "0536536243",
    },
    {
        "email": "demo.doctor16@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Abdelhalim",
        "last_name": "Naji",
        "specialty": "Pédiatrie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en pédiatrie à Oujda.",
        "fee": 0,
        "phone": "0658584545",
    },
    {
        "email": "demo.doctor17@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Abderrahim",
        "last_name": "Zaazaa",
        "specialty": "Pédiatrie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en pédiatrie à Oujda.",
        "fee": 0,
        "phone": "0536686400",
    },
    {
        "email": "demo.doctor18@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Amal",
        "last_name": "Hassaine",
        "specialty": "Pédiatrie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en pédiatrie à Oujda.",
        "fee": 0,
        "phone": "0614702810",
    },
    {
        "email": "demo.doctor19@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Bouazza",
        "last_name": "Taybi",
        "specialty": "Pédiatrie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en pédiatrie à Oujda.",
        "fee": 0,
        "phone": "0536682705",
    },
    {
        "email": "demo.doctor20@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Mohamed",
        "last_name": "Chabab",
        "specialty": "Pédiatrie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en pédiatrie à Oujda.",
        "fee": 0,
        "phone": "0616465657",
    },
    {
        "email": "demo.doctor21@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Fatima",
        "last_name": "Alehyane",
        "specialty": "Pédiatrie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en pédiatrie à Oujda.",
        "fee": 0,
        "phone": "0536682705",
    },
    {
        "email": "demo.doctor22@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Hassan",
        "last_name": "Guemmi",
        "specialty": "Pédiatrie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en pédiatrie à Oujda.",
        "fee": 0,
        "phone": "0536686164",
    },
    {
        "email": "demo.doctor23@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Benyounes",
        "last_name": "Melhaoui",
        "specialty": "Pédiatrie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en pédiatrie à Oujda.",
        "fee": 0,
        "phone": "0536706600",
    },
    {
        "email": "demo.doctor24@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Mohamed Chokri",
        "last_name": "Derkaoui",
        "specialty": "Pédiatrie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en pédiatrie à Oujda.",
        "fee": 0,
        "phone": "0536697770",
    },
    {
        "email": "demo.doctor25@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Mohamed",
        "last_name": "Eljabri",
        "specialty": "Pédiatrie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en pédiatrie à Oujda.",
        "fee": 0,
        "phone": "0536682705",
    },
    {
        "email": "demo.doctor26@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Nabil",
        "last_name": "Chiker",
        "specialty": "Pédiatrie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en pédiatrie à Oujda.",
        "fee": 0,
        "phone": "0536684400",
    },
    {
        "email": "demo.doctor27@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Najlae",
        "last_name": "Nassiri",
        "specialty": "Pédiatrie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en pédiatrie à Oujda.",
        "fee": 0,
        "phone": "0538709844",
    },
    {
        "email": "demo.doctor28@mediconnect.ai",
        "password": "doctor123",
        "first_name": "Nassera",
        "last_name": "Tazi",
        "specialty": "Pédiatrie",
        "city": "Oujda",
        "bio": "Profil de démonstration basé sur une fiche professionnelle publique en pédiatrie à Oujda.",
        "fee": 0,
        "phone": "0536682705",
    },
]



PATIENTS = [
    {
        "email": "patient@mediconnect.ai",
        "password": "patient123",
        "first_name": "Alice",
        "last_name": "Dupont",
    },
    {
        "email": "patient2@mediconnect.ai",
        "password": "patient123",
        "first_name": "Karim",
        "last_name": "Haddad",
    },
]


def _get_or_create_user(db, email, password, role):
    """Récupère un utilisateur par email ou le crée."""

    user = db.query(User).filter(User.email == email).first()

    if user:
        return user

    user = User(
        email=email,
        hashed_password=hash_password(password),
        role=role,
    )

    db.add(user)
    db.flush()

    return user


def _get_or_create_specialties(db):
    """Récupère ou crée les spécialités."""

    specialties = {}

    for name in SPECIALTIES:
        specialty = (
            db.query(Specialty)
            .filter(Specialty.name == name)
            .first()
        )

        if not specialty:
            specialty = Specialty(
                name=name,
                description=f"Consultations de {name.lower()}.",
            )
            db.add(specialty)
            db.flush()

        specialties[name] = specialty

    return specialties


def _get_or_create_clinic(db, data):
    """Récupère ou crée une clinique selon son nom et sa ville."""

    city = data["city"]
    clinic_name = data.get("clinic_name")

    # Nom neutre pour les profils sans clinique renseignée.
    if not clinic_name:
        clinic_name = f"Cabinet de démonstration - {city}"

    clinic = (
        db.query(Clinic)
        .filter(
            Clinic.name == clinic_name,
            Clinic.city == city,
        )
        .first()
    )

    if not clinic:
        clinic = Clinic(
            name=clinic_name,
            address=data.get("clinic_address") or "",
            city=city,
            phone=data.get("clinic_phone") or "",
        )
        db.add(clinic)
        db.flush()

    return clinic


def _get_or_create_doctor(db, data, specialties, clinic):
    """Récupère ou crée un médecin et son profil."""

    user = _get_or_create_user(
        db,
        data["email"],
        data["password"],
        "DOCTOR",
    )

    profile = (
        db.query(DoctorProfile)
        .filter(DoctorProfile.user_id == user.id)
        .first()
    )

    if not profile:
        profile = DoctorProfile(
            user_id=user.id,
            first_name=data["first_name"],
            last_name=data["last_name"],
            phone=data.get("phone", ""),
            specialty_id=specialties[data["specialty"]].id,
            clinic_id=clinic.id,
            city=data["city"],
            bio=data["bio"],
            consultation_fee=data["fee"],
        )

        db.add(profile)
        db.flush()

    # Création des disponibilités uniquement si elles sont absentes.
    for day in range(5):
        availability = (
            db.query(Availability)
            .filter(
                Availability.doctor_id == profile.id,
                Availability.day_of_week == day,
                Availability.start_time == time(9, 0),
                Availability.end_time == time(17, 0),
            )
            .first()
        )

        if not availability:
            db.add(
                Availability(
                    doctor_id=profile.id,
                    day_of_week=day,
                    start_time=time(9, 0),
                    end_time=time(17, 0),
                )
            )

    db.flush()

    return user, profile


def _get_or_create_patient(db, data):
    """Récupère ou crée un patient et son profil."""

    user = _get_or_create_user(
        db,
        data["email"],
        data["password"],
        "PATIENT",
    )

    profile = (
        db.query(PatientProfile)
        .filter(PatientProfile.user_id == user.id)
        .first()
    )

    if not profile:
        profile = PatientProfile(
            user_id=user.id,
            first_name=data["first_name"],
            last_name=data["last_name"],
            phone="0611223344",
        )

        db.add(profile)
        db.flush()

    return user, profile


def _get_or_create_appointment(
    db,
    doctor_id,
    patient_id,
    appointment_date,
    start_time,
    end_time,
    reason,
    status,
):
    """Crée un rendez-vous uniquement si le créneau est absent."""

    appointment = (
        db.query(Appointment)
        .filter(
            Appointment.doctor_id == doctor_id,
            Appointment.appointment_date == appointment_date,
            Appointment.start_time == start_time,
        )
        .first()
    )

    if appointment:
        return

    db.add(
        Appointment(
            doctor_id=doctor_id,
            patient_id=patient_id,
            appointment_date=appointment_date,
            start_time=start_time,
            end_time=end_time,
            reason=reason,
            status=status,
        )
    )


def run_seed() -> None:
    """Initialise les données de démonstration sans doublons."""

    db = SessionLocal()

    try:
        specialties = _get_or_create_specialties(db)

        # Compte administrateur.
        _get_or_create_user(
            db,
            "admin@mediconnect.ai",
            "admin123",
            "ADMIN",
        )

        # Médecins et cliniques.
        doctors = {}

        for data in DOCTORS:
            clinic = _get_or_create_clinic(db, data)

            doctors[data["email"]] = _get_or_create_doctor(
                db,
                data,
                specialties,
                clinic,
            )

        # Patients.
        patients = []

        for data in PATIENTS:
            patients.append(
                _get_or_create_patient(db, data)
            )

        # Secrétaire.
        secretary_user = _get_or_create_user(
            db,
            "secretaire@mediconnect.ai",
            "secretary123",
            "SECRETARY",
        )

        secretary_profile = (
            db.query(SecretaryProfile)
            .filter(SecretaryProfile.user_id == secretary_user.id)
            .first()
        )

        if not secretary_profile:
            first_doctor = doctors["dr.martin@mediconnect.ai"][1]

            db.add(
                SecretaryProfile(
                    user_id=secretary_user.id,
                    first_name="Nadia",
                    last_name="Perrot",
                    phone="0655667788",
                    doctor_id=first_doctor.id,
                )
            )

        # Rendez-vous de démonstration.
        first_doctor = doctors["dr.martin@mediconnect.ai"][1]
        general_doctor = doctors["dr.girard@mediconnect.ai"][1]

        today = date.today()

        for index, (_, patient_profile) in enumerate(patients):
            appointment_date = today + timedelta(days=index + 1)

            while appointment_date.weekday() >= 5:
                appointment_date += timedelta(days=1)

            _get_or_create_appointment(
                db,
                first_doctor.id,
                patient_profile.id,
                appointment_date,
                time(9, 0),
                time(9, 30),
                "Consultation de suivi",
                "PENDING",
            )

            _get_or_create_appointment(
                db,
                general_doctor.id,
                patient_profile.id,
                appointment_date,
                time(10, 0),
                time(10, 30),
                "Bilan annuel",
                "CONFIRMED",
            )

        db.commit()

        logger.info(
            "Données de démonstration vérifiées et initialisées."
        )

    except Exception:
        db.rollback()
        logger.exception(
            "Erreur lors de l'initialisation des données de démonstration."
        )
        raise

    finally:
        db.close()
