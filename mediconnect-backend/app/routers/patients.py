from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db, require_roles
from app.models.models import Appointment, User
from app.schemas.schemas import AppointmentOut, PatientProfileUpdate
from app.services.appointment_service import set_status

router = APIRouter(prefix="/api/patients", tags=["patients"])


@router.get("/profile")
def get_profile(user: User = Depends(require_roles("PATIENT")), db: Session = Depends(get_db)):
    p = user.patient_profile
    if not p:
        raise HTTPException(404, "Profil patient introuvable.")
    return {
        "id": p.id,
        "first_name": p.first_name,
        "last_name": p.last_name,
        "phone": p.phone,
        "date_of_birth": str(p.date_of_birth) if p.date_of_birth else None,
        "address": p.address,
    }


@router.put("/profile")
def update_profile(
    payload: PatientProfileUpdate,
    user: User = Depends(require_roles("PATIENT")),
    db: Session = Depends(get_db),
):
    p = user.patient_profile
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(p, field, value)
    db.commit()
    return {"message": "Profil mis à jour."}


@router.get("/appointments", response_model=list[AppointmentOut])
def my_appointments(
    user: User = Depends(require_roles("PATIENT")), db: Session = Depends(get_db)
):
    return _serialize(
        db.query(Appointment)
        .filter(Appointment.patient_id == user.patient_profile.id)
        .order_by(Appointment.appointment_date.desc(), Appointment.start_time.desc())
        .all()
    )


def _serialize(appts):
    out = []
    for a in appts:
        out.append(
            AppointmentOut(
                id=a.id,
                appointment_date=a.appointment_date,
                start_time=a.start_time,
                end_time=a.end_time,
                reason=a.reason or "",
                status=a.status,
                doctor_id=a.doctor_id,
                doctor_name=f"Dr {a.doctor.first_name} {a.doctor.last_name}",
                doctor_specialty=a.doctor.specialty.name if a.doctor.specialty else "",
                patient_id=a.patient_id,
                patient_name=f"{a.patient.first_name} {a.patient.last_name}",
            )
        )
    return out
