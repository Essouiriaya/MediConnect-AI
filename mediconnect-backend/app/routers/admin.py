from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, require_roles
from app.models.models import (
    Appointment, DoctorProfile, PatientProfile, Specialty, User,
)
from app.schemas.schemas import AdminStats, SpecialtyOut

router = APIRouter(prefix="/api/admin", tags=["admin"], dependencies=[Depends(require_roles("ADMIN"))])


@router.get("/dashboard", response_model=AdminStats)
def dashboard(db: Session = Depends(get_db)):
    total_patients = db.query(func.count(PatientProfile.id)).scalar() or 0
    total_doctors = db.query(func.count(DoctorProfile.id)).scalar() or 0
    total_appointments = db.query(func.count(Appointment.id)).scalar() or 0
    pending = (
        db.query(func.count(Appointment.id)).filter(Appointment.status == "PENDING").scalar() or 0
    )

    by_status = dict(
        db.query(Appointment.status, func.count(Appointment.id)).group_by(Appointment.status).all()
    )
    today = date.today()
    by_day = []
    for i in range(13, -1, -1):
        d = today - timedelta(days=i)
        count = (
            db.query(func.count(Appointment.id))
            .filter(Appointment.appointment_date == d)
            .scalar()
            or 0
        )
        by_day.append({"date": str(d), "count": count})

    return AdminStats(
        total_patients=total_patients,
        total_doctors=total_doctors,
        total_appointments=total_appointments,
        pending_appointments=pending,
        appointments_by_status=by_status,
        appointments_by_day=by_day,
    )


@router.get("/users")
def list_users(
    page: int = 1, size: int = 10, search: str = "", db: Session = Depends(get_db)
):
    query = db.query(User)
    if search:
        query = query.filter(User.email.ilike(f"%{search}%"))
    total = query.count()
    users = (
        query.order_by(User.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )
    return {
        "total": total,
        "page": page,
        "size": size,
        "items": [{"id": u.id, "email": u.email, "role": u.role, "is_active": u.is_active} for u in users],
    }


@router.get("/statistics")
def statistics(db: Session = Depends(get_db)):
    return dashboard(db)


@router.patch("/users/{user_id}/toggle-active")
def toggle_user(user_id: int, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(404, "Utilisateur introuvable.")
    user.is_active = not user.is_active
    db.commit()
    return {"id": user.id, "is_active": user.is_active}


@router.post("/specialties", response_model=SpecialtyOut, status_code=201)
def create_specialty(payload: SpecialtyOut, db: Session = Depends(get_db)):
    if db.query(Specialty).filter(Specialty.name == payload.name).first():
        raise HTTPException(409, "Cette spécialité existe déjà.")
    spec = Specialty(name=payload.name, description=payload.description or "")
    db.add(spec)
    db.commit()
    return spec


@router.delete("/specialties/{specialty_id}")
def delete_specialty(specialty_id: int, db: Session = Depends(get_db)):
    spec = db.get(Specialty, specialty_id)
    if not spec:
        raise HTTPException(404, "Spécialité introuvable.")
    if spec.doctors:
        raise HTTPException(409, "Des médecins sont rattachés à cette spécialité.")
    db.delete(spec)
    db.commit()
    return {"message": "Spécialité supprimée."}
