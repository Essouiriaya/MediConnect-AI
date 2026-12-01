from datetime import date, time

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.models import Appointment
from app.services import doctor_service, notification_service


def create_appointment(
    db: Session, patient_id: int, doctor_id: int, d: date, start: time, reason: str
) -> Appointment:
    if not doctor_service.is_slot_valid(db, doctor_id, d, start):
        raise HTTPException(status_code=409, detail="Ce créneau n'est plus disponible.")

    appt = Appointment(
        doctor_id=doctor_id,
        patient_id=patient_id,
        appointment_date=d,
        start_time=start,
        end_time=doctor_service.slot_end(start),
        reason=reason,
        status="PENDING",
    )
    db.add(appt)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Ce créneau vient d'être réservé par un autre patient."
        )
    db.refresh(appt)

    from app.models.models import User

    doctor_user = (
        db.query(User)
        .filter(User.id == appt.doctor.user_id)
        .first()
    )
    if doctor_user:
        notification_service.notify(
            db,
            doctor_user.id,
            "Nouvelle demande de rendez-vous",
            f"Un patient a demandé un rendez-vous le {d} à {start}.",
        )
    return appt


def set_status(db: Session, appt: Appointment, new_status: str, actor_role: str) -> Appointment:
    allowed = {
        "PATIENT": {"CANCELLED"},
        "DOCTOR": {"CONFIRMED", "CANCELLED", "COMPLETED", "PENDING"},
        "SECRETARY": {"CONFIRMED", "CANCELLED", "COMPLETED"},
        "ADMIN": {"CONFIRMED", "CANCELLED", "COMPLETED"},
    }
    if new_status not in allowed.get(actor_role, set()):
        raise HTTPException(status_code=403, detail="Transition de statut non autorisée.")
    appt.status = new_status
    db.commit()
    db.refresh(appt)

    if new_status in ("CONFIRMED", "CANCELLED"):
        notification_service.notify(
            db,
            appt.patient.user_id,
            f"Rendez-vous {new_status.lower()}",
            f"Votre rendez-vous du {appt.appointment_date} à {appt.start_time} est {new_status.lower()}.",
        )
    return appt
