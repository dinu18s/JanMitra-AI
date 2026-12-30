from sqlalchemy.orm import Session
from app.models import GovernmentScheme, Notification, SavedScheme, UserChecklist


def create_verified_scheme_notifications(db: Session, scheme: GovernmentScheme, event_note: str):
    """Notifies users who saved the scheme ONLY when scheme/deadline info is admin-verified."""
    if scheme.verification_status != "approved":
        return 0
    saved_rows = db.query(SavedScheme).filter(SavedScheme.scheme_id == scheme.id).all()
    count = 0
    for row in saved_rows:
        db.add(Notification(
            user_id=row.user_id,
            scheme_id=scheme.id,
            notif_type="scheme_update",
            title=f"Verified Update: {scheme.title}",
            message=event_note,
            is_read=False,
            is_verified=True,
        ))
        count += 1
    if count:
        db.commit()
    return count


def ensure_checklist_reminder_notification(db: Session, user_id: int, scheme: GovernmentScheme):
    missing_count = (
        db.query(UserChecklist)
        .filter(
            UserChecklist.user_id == user_id,
            UserChecklist.scheme_id == scheme.id,
            UserChecklist.status != "available",
        )
        .count()
    )
    if missing_count == 0:
        return
    existing = (
        db.query(Notification)
        .filter(
            Notification.user_id == user_id,
            Notification.scheme_id == scheme.id,
            Notification.notif_type == "incomplete_checklist",
            Notification.is_read.is_(False),
        )
        .first()
    )
    if not existing:
        db.add(Notification(
            user_id=user_id,
            scheme_id=scheme.id,
            notif_type="incomplete_checklist",
            title=f"Checklist Incomplete: {scheme.title}",
            message=f"You have {missing_count} document(s) marked missing or pending verification for {scheme.title}.",
            is_read=False,
            is_verified=True,
        ))
        db.commit()
