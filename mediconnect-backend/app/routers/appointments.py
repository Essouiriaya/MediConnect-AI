from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db, require_roles
from app.models.models import Appointment, SecretaryProfile, User
from app.schemas.schemas import (
    AppointmentCreate, AppointmentOut, AppointmentStatusUpdate,
)
from app.services import appointment_service
from app.routers.patients import _serialize

router = APIRouter(prefix="/api/appointments", tags=["appointments"])


@router.post("", response_model=AppointmentOut, status_code=201)
def create_appointment(
    payload: AppointmentCreate,
    user: User = Depends(require_roles("PATIENT")),
    db: Session = Depends(get_db),
):
    appt = appointment_service.create_appointment(
        db,
        patient_id=user.patient_profile.id,
        doctor_id=payload.doctor_id,
        d=payload.appointment_date,
        start=payload.start_time,
        reason=payload.reason,
    )
    return _serialize([appt])[0]


def _can_view(user: User, appt: Appointment, db: Session) -> bool:
    if user.role == "ADMIN":
        return True
    if user.role == "PATIENT":
        return appt.patient_id == user.patient_profile.id
    if user.role == "DOCTOR":
        return appt.doctor_id == user.doctor_profile.id
    if user.role == "SECRETARY":
        sec = db.query(SecretaryProfile).filter(SecretaryProfile.user_id == user.id).first()
        return sec is not None and sec.doctor_id == appt.doctor_id
    return False


@router.get("/my", response_model=list[AppointmentOut])
def my_appointments(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role == "PATIENT":
        appts = (
            db.query(Appointment)
            .filter(Appointment.patient_id == user.patient_profile.id)
            .order_by(Appointment.appointment_date.desc(), Appointment.start_time.desc())
            .all()
        )
    elif user.role == "DOCTOR":
        appts = (
            db.query(Appointment)
            .filter(Appointment.doctor_id == user.doctor_profile.id)
            .order_by(Appointment.appointment_date.desc(), Appointment.start_time.desc())
            .all()
        )
    elif user.role == "SECRETARY":
        sec = db.query(SecretaryProfile).filter(SecretaryProfile.user_id == user.id).first()
        if not sec or sec.doctor_id is None:
            return []
        appts = (
            db.query(Appointment)
            .filter(Appointment.doctor_id == sec.doctor_id)
            .order_by(Appointment.appointment_date.desc(), Appointment.start_time.desc())
            .all()
        )
    else:
        appts = db.query(Appointment).all()
    return _serialize(appts)


@router.get("/{appointment_id}", response_model=AppointmentOut)
def get_appointment(
    appointment_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    appt = db.get(Appointment, appointment_id)
    if not appt:
        raise HTTPException(404, "Rendez-vous introuvable.")
    if not _can_view(user, appt, db):
        raise HTTPException(403, "Accès refusé.")
    return _serialize([appt])[0]


@router.patch("/{appointment_id}/status", response_model=AppointmentOut)
def update_status(
    appointment_id: int,
    payload: AppointmentStatusUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    appt = db.get(Appointment, appointment_id)
    if not appt:
        raise HTTPException(404, "Rendez-vous introuvable.")
    if not _can_view(user, appt, db):
        raise HTTPException(403, "Accès refusé.")
    appt = appointment_service.set_status(db, appt, payload.status, user.role)
    return _serialize([appt])[0]


@router.delete("/{appointment_id}", response_model=AppointmentOut)
def cancel_appointment(
    appointment_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    appt = db.get(Appointment, appointment_id)
    if not appt:
        raise HTTPException(404, "Rendez-vous introuvable.")
    if not _can_view(user, appt, db):
        raise HTTPException(403, "Accès refusé.")
    appt = appointment_service.set_status(db, appt, "CANCELLED", user.role)
    return _serialize([appt])[0]
