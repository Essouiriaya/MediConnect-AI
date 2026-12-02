from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db, require_roles
from app.models.models import (
    Appointment, Availability, DoctorProfile, Specialty, Unavailability, User,
)
from app.schemas.schemas import (
    AvailabilityIn, DoctorOut, DoctorProfileUpdate, SlotOut, SpecialtyOut, UnavailabilityIn,
)
from app.services import doctor_service

router = APIRouter(prefix="/api/doctors", tags=["doctors"])


@router.get("", response_model=list[DoctorOut])
def list_doctors(
    q: str | None = None,
    specialty_id: int | None = None,
    city: str | None = None,
    db: Session = Depends(get_db),
):
    return doctor_service.search_doctors(db, q=q, specialty_id=specialty_id, city=city)


@router.get("/{doctor_id}", response_model=DoctorOut)
def get_doctor(doctor_id: int, db: Session = Depends(get_db)):
    doctor = db.get(DoctorProfile, doctor_id)
    if not doctor:
        raise HTTPException(404, "Médecin introuvable.")
    return doctor


@router.get("/{doctor_id}/availability", response_model=list[SlotOut])
def get_availability(doctor_id: int, date: str, db: Session = Depends(get_db)):
    from datetime import date as date_cls

    try:
        d = date_cls.fromisoformat(date)
    except ValueError:
        raise HTTPException(422, "Date invalide, format attendu : AAAA-MM-JJ.")
    if not db.get(DoctorProfile, doctor_id):
        raise HTTPException(404, "Médecin introuvable.")
    slots = doctor_service.get_available_slots(db, doctor_id, d)
    return [SlotOut(date=d, time=s) for s in slots]


@router.put("/profile")
def update_profile(
    payload: DoctorProfileUpdate,
    user: User = Depends(require_roles("DOCTOR")),
    db: Session = Depends(get_db),
):
    d = user.doctor_profile
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(d, field, value)
    db.commit()
    return {"message": "Profil mis à jour."}


@router.post("/me/availability", status_code=201)
def add_availability(
    payload: AvailabilityIn,
    user: User = Depends(require_roles("DOCTOR")),
    db: Session = Depends(get_db),
):
    if payload.start_time >= payload.end_time:
        raise HTTPException(422, "L'heure de début doit être avant l'heure de fin.")
    av = Availability(
        doctor_id=user.doctor_profile.id,
        day_of_week=payload.day_of_week,
        start_time=payload.start_time,
        end_time=payload.end_time,
    )
    db.add(av)
    db.commit()
    return {"id": av.id}


@router.post("/me/unavailability", status_code=201)
def add_unavailability(
    payload: UnavailabilityIn,
    user: User = Depends(require_roles("DOCTOR")),
    db: Session = Depends(get_db),
):
    if payload.start_date > payload.end_date:
        raise HTTPException(422, "La date de début doit être avant la date de fin.")
    un = Unavailability(
        doctor_id=user.doctor_profile.id,
        start_date=payload.start_date,
        end_date=payload.end_date,
        reason=payload.reason,
    )
    db.add(un)
    db.commit()
    return {"id": un.id}


@router.get("/me/appointments")
def my_appointments(
    user: User = Depends(require_roles("DOCTOR")), db: Session = Depends(get_db)
):
    appts = (
        db.query(Appointment)
        .filter(Appointment.doctor_id == user.doctor_profile.id)
        .order_by(Appointment.appointment_date.desc(), Appointment.start_time.desc())
        .all()
    )
    return [
        {
            "id": a.id,
            "date": str(a.appointment_date),
            "start_time": str(a.start_time),
            "end_time": str(a.end_time),
            "status": a.status,
            "reason": a.reason,
            "patient_id": a.patient_id,
            "patient_name": f"{a.patient.first_name} {a.patient.last_name}",
            "patient_phone": a.patient.phone,
        }
        for a in appts
    ]


@router.get("/specialties/list", response_model=list[SpecialtyOut])
def list_specialties(db: Session = Depends(get_db)):
    return db.query(Specialty).order_by(Specialty.name).all()