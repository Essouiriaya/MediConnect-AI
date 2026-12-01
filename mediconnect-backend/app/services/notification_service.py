from sqlalchemy.orm import Session

from app.models.models import Notification, User


def notify(db: Session, user_id: int, title: str, message: str):
    notif = Notification(user_id=user_id, title=title, message=message)
    db.add(notif)
    db.commit()
    return notif


def notify_role(db: Session, users: list[User], title: str, message: str):
    for u in users:
        db.add(Notification(user_id=u.id, title=title, message=message))
    db.commit()
