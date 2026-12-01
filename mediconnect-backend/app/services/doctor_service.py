from datetime import date, datetime, time, timedelta

from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.models.models import (
    Appointment, Availability, DoctorProfile, Unavailability,
)

SLOT_MINUTES = 30
BUSY_STATUSES = ("PENDING", "CONFIRMED")


def search_doctors(
    db: Session, q: str | None = None, specialty_id: int | None = None, city: str | None = None
) -> list[DoctorProfile]:
    query = db.query(DoctorProfile).options(
        joinedload(DoctorProfile.specialty), joinedload(DoctorProfile.clinic)
    )
    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(DoctorProfile.first_name.ilike(like), DoctorProfile.last_name.ilike(like))
        )
    if specialty_id:
        query = query.filter(DoctorProfile.specialty_id == specialty_id)
    if city:
        query = query.filter(DoctorProfile.city.ilike(f"%{city}%"))
    return query.order_by(DoctorProfile.last_name).all()


def is_unavailable(doctor_id: int, d: date, db: Session) -> bool:
    return (
        db.query(Unavailability)
        .filter(
            Unavailability.doctor_id == doctor_id,
            Unavailability.start_date <= d,
            Unavailability.end_date >= d,
        )
        .first()
        is not None
    )


def get_available_slots(db: Session, doctor_id: int, d: date) -> list[str]:
    if d < date.today() or is_unavailable(doctor_id, d, db):
        return []

    day_of_week = d.weekday()
    availabilities = (
        db.query(Availability)
        .filter(Availability.doctor_id == doctor_id, Availability.day_of_week == day_of_week)
        .all()
    )

    taken = {
        (a.appointment_date, a.start_time)
        for a in db.query(Appointment).filter(
            Appointment.doctor_id == doctor_id,
            Appointment.appointment_date == d,
            Appointment.status.in_(BUSY_STATUSES),
        )
    }

    now = datetime.now()
    slots = []
    for av in availabilities:
        current = datetime.combine(d, av.start_time)
        end = datetime.combine(d, av.end_time)
        while current + timedelta(minutes=SLOT_MINUTES) <= end:
            t = current.time()
            if (d, t) not in taken and (d > now.date() or current >= now):
                slots.append(t.strftime("%H:%M"))
            current += timedelta(minutes=SLOT_MINUTES)
    return slots


def slot_end(start: time) -> time:
    dt = datetime.combine(date.today(), start) + timedelta(minutes=SLOT_MINUTES)
    return dt.time()


def is_slot_valid(db: Session, doctor_id: int, d: date, start: time) -> bool:
    return start.strftime("%H:%M") in get_available_slots(db, doctor_id, d)
