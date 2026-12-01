from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.models.models import User

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/me")
def read_me(user: User = Depends(get_current_user)):
    return {"id": user.id, "email": user.email, "role": user.role}
