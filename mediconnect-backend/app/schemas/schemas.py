from datetime import date, time, datetime
from typing import Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    phone: str = ""


class PatientProfileUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    date_of_birth: Optional[date] = None
    address: Optional[str] = None


class DoctorProfileUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    bio: Optional[str] = None
    consultation_fee: Optional[float] = None
    city: Optional[str] = None
    clinic_id: Optional[int] = None


class SpecialtyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class ClinicOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    city: str
    address: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    role: str


class DoctorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    first_name: str
    last_name: str
    phone: str
    bio: str
    consultation_fee: float
    city: str
    specialty_id: int
    specialty: Optional[SpecialtyOut] = None
    clinic: Optional[ClinicOut] = None


class AvailabilityIn(BaseModel):
    day_of_week: int = Field(ge=0, le=6)
    start_time: time
    end_time: time


class UnavailabilityIn(BaseModel):
    start_date: date
    end_date: date
    reason: str = ""


class SlotOut(BaseModel):
    date: date
    time: str


class AppointmentCreate(BaseModel):
    doctor_id: int
    appointment_date: date
    start_time: time
    reason: str = ""


class AppointmentStatusUpdate(BaseModel):
    status: str = Field(pattern="^(PENDING|CONFIRMED|CANCELLED|COMPLETED)$")


class AppointmentOut(BaseModel):
    id: int
    appointment_date: date
    start_time: time
    end_time: time
    reason: str
    status: str
    doctor_id: int
    doctor_name: str = ""
    doctor_specialty: str = ""
    patient_id: int
    patient_name: str = ""


class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    message: str
    is_read: bool
    created_at: object



class ChatAsk(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: Optional[int] = Field(default=None, gt=0)

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Le message ne peut pas être vide.")

        return value


class ChatMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    content: str
    sources: str = "[]"
    created_at: datetime


class ChatSessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    created_at: datetime


class ChatResponse(BaseModel):
    session_id: int
    answer: str
    sources: list[str]



class AdminStats(BaseModel):
    total_patients: int
    total_doctors: int
    total_appointments: int
    pending_appointments: int
    appointments_by_status: dict
    appointments_by_day: list
