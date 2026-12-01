from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.models.models import User
from app.schemas.schemas import Token, UserCreate, UserOut
from app.services.notification_service import notify

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=Token, status_code=201)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=409, detail="Cet email est déjà utilisé.")

    from app.models.models import PatientProfile

    user = User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role="PATIENT",
    )
    db.add(user)
    db.flush()
    db.add(
        PatientProfile(
            user_id=user.id,
            first_name=payload.first_name,
            last_name=payload.last_name,
            phone=payload.phone,
        )
    )
    db.commit()
    notify(db, user.id, "Bienvenue sur MediConnect AI", "Votre compte a été créé avec succès.")
    token = create_access_token({"sub": str(user.id)})
    return Token(access_token=token)


@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form.username).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect.")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Compte désactivé.")
    return Token(access_token=create_access_token({"sub": str(user.id)}))


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    profile = None
    if user.role == "PATIENT" and user.patient_profile:
        p = user.patient_profile
        profile = {
            "first_name": p.first_name,
            "last_name": p.last_name,
            "phone": p.phone,
            "date_of_birth": str(p.date_of_birth) if p.date_of_birth else None,
            "address": p.address,
        }
    elif user.role == "DOCTOR" and user.doctor_profile:
        d = user.doctor_profile
        profile = {
            "first_name": d.first_name,
            "last_name": d.last_name,
            "phone": d.phone,
            "bio": d.bio,
            "consultation_fee": d.consultation_fee,
            "city": d.city,
            "specialty_id": d.specialty_id,
        }
    elif user.role == "SECRETARY" and user.secretary_profile:
        s = user.secretary_profile
        profile = {
            "first_name": s.first_name,
            "last_name": s.last_name,
            "phone": s.phone,
            "doctor_id": s.doctor_id,
        }
    return {"id": user.id, "email": user.email, "role": user.role, "profile": profile}
