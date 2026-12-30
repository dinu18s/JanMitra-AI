import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    ChatConversation,
    Notification,
    SavedScheme,
    ServiceCase,
    SupportTicket,
    User,
    UserChecklist,
    UserFeedback,
)
from app.security import get_current_user, get_session_token, require_authenticated_user

router = APIRouter(prefix="/api", tags=["Dashboard, Notifications & Feedback"])


class FeedbackRequest(BaseModel):
    feedback_type: str = "rating"  # rating, incorrect_info, human_assistance, general
    rating: Optional[int] = Field(default=None, ge=1, le=5)
    conversation_id: Optional[int] = None
    message_id: Optional[int] = None
    scheme_id: Optional[int] = None
    contact_info: Optional[str] = None
    comment: str = Field(min_length=2, max_length=2000)


@router.get("/dashboard")
def get_dashboard_data(
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    if user:
        convs = db.query(ChatConversation).filter(ChatConversation.user_id == user.id).order_by(ChatConversation.updated_at.desc()).limit(10).all()
        cases = db.query(ServiceCase).filter(ServiceCase.user_id == user.id).order_by(ServiceCase.updated_at.desc()).limit(10).all()
        saved = db.query(SavedScheme).filter(SavedScheme.user_id == user.id).all()
        notifs = db.query(Notification).filter(Notification.user_id == user.id).order_by(Notification.created_at.desc()).limit(15).all()
        checklists = db.query(UserChecklist).filter(UserChecklist.user_id == user.id).all()
    else:
        convs = db.query(ChatConversation).filter(ChatConversation.session_token == sid, ChatConversation.user_id.is_(None)).order_by(ChatConversation.updated_at.desc()).limit(10).all()
        cases = db.query(ServiceCase).filter(ServiceCase.session_token == sid, ServiceCase.user_id.is_(None)).order_by(ServiceCase.updated_at.desc()).limit(10).all()
        saved = []
        notifs = []
        checklists = db.query(UserChecklist).filter(UserChecklist.session_token == sid, UserChecklist.user_id.is_(None)).all()

    return {
        "guest_mode": user is None,
        "conversations": [
            {
                "id": c.id,
                "title": c.title,
                "current_language": c.current_language,
                "active_scheme_id": c.active_scheme_id,
                "updated_at": c.updated_at.isoformat() if c.updated_at else None,
            }
            for c in convs
        ],
        "saved_schemes": [
            {
                "id": s.scheme.id,
                "title": s.scheme.title,
                "scheme_code": s.scheme.scheme_code,
                "state": s.scheme.state,
                "official_url": s.scheme.official_url,
                "last_verified_date": s.scheme.last_verified_date,
            }
            for s in saved if s.scheme and s.scheme.verification_status == "approved"
        ],
        "service_cases": [
            {
                "id": sc.id,
                "case_reference": sc.case_reference or f"JM-CASE-{sc.id:04d}",
                "scheme_id": sc.scheme_id,
                "scheme_title": sc.scheme.title if sc.scheme else "",
                "eligibility_status": sc.eligibility_status,
                "recommended_action": sc.recommended_action,
                "has_pdf": bool(sc.pdf_report_path),
                "updated_at": sc.updated_at.isoformat() if sc.updated_at else None,
            }
            for sc in cases
        ],
        "checklist_summary": {
            "total": len(checklists),
            "available": sum(1 for i in checklists if i.status == "available"),
            "missing": sum(1 for i in checklists if i.status == "missing"),
            "needs_verification": sum(1 for i in checklists if i.status == "needs_verification"),
        },
        "notifications": [
            {
                "id": n.id,
                "title": n.title,
                "message": n.message,
                "notif_type": n.notif_type,
                "is_read": n.is_read,
                "scheme_id": n.scheme_id,
                "created_at": n.created_at.isoformat() if n.created_at else None,
            }
            for n in notifs
        ],
    }


@router.get("/notifications")
def list_notifications(user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)):
    if not user:
        return {"unread_count": 0, "notifications": []}
    notifs = db.query(Notification).filter(Notification.user_id == user.id).order_by(Notification.created_at.desc()).limit(25).all()
    return {
        "unread_count": sum(1 for n in notifs if not n.is_read),
        "notifications": [
            {
                "id": n.id,
                "title": n.title,
                "message": n.message,
                "notif_type": n.notif_type,
                "is_read": n.is_read,
                "scheme_id": n.scheme_id,
                "created_at": n.created_at.isoformat() if n.created_at else None,
            }
            for n in notifs
        ],
    }


@router.patch("/notifications/{notif_id}/read")
def mark_notification_read(
    notif_id: int,
    user: User = Depends(require_authenticated_user),
    db: Session = Depends(get_db),
):
    n = db.query(Notification).filter(Notification.id == notif_id, Notification.user_id == user.id).first()
    if not n:
        raise HTTPException(status_code=404, detail="Notification not found.")
    n.is_read = True
    db.commit()
    return {"id": n.id, "is_read": True}


@router.post("/feedback")
def submit_feedback(
    payload: FeedbackRequest,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    fb = UserFeedback(
        user_id=user.id if user else None,
        session_token=sid,
        conversation_id=payload.conversation_id,
        message_id=payload.message_id,
        scheme_id=payload.scheme_id,
        feedback_type=payload.feedback_type,
        rating=payload.rating,
        contact_info=payload.contact_info,
        comment=payload.comment.strip(),
        status="open",
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return {
        "id": fb.id,
        "ticket_code": f"TKT-{fb.id:04d}" if fb.feedback_type == "human_assistance" else None,
        "status": fb.status,
        "message": "Your request has been recorded for review.",
    }


class SupportTicketCreateRequest(BaseModel):
    scheme_id: Optional[int] = None
    contact_info: str = Field(min_length=3, max_length=160)
    subject: str = Field(default="Citizen Assistance Request", max_length=200)
    description: str = Field(min_length=3, max_length=2000)


@router.post("/support/tickets")
def create_support_ticket(
    payload: SupportTicketCreateRequest,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    ticket = SupportTicket(
        ticket_code="TKT-PENDING",
        user_id=user.id if user else None,
        session_token=sid,
        scheme_id=payload.scheme_id,
        contact_info=payload.contact_info.strip(),
        subject=payload.subject.strip(),
        description=payload.description.strip(),
        status="open",
    )
    db.add(ticket)
    db.flush()
    ticket.ticket_code = f"TKT-{ticket.id:04d}"
    db.commit()
    db.refresh(ticket)
    return {
        "id": ticket.id,
        "ticket_code": ticket.ticket_code,
        "status": ticket.status,
        "subject": ticket.subject,
        "message": f"Support ticket {ticket.ticket_code} created for human assistance.",
    }


@router.get("/support/tickets")
@router.get("/tickets")
def list_my_tickets(
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    tq = db.query(SupportTicket)
    fq = db.query(UserFeedback).filter(UserFeedback.feedback_type == "human_assistance")
    if user:
        tq = tq.filter(SupportTicket.user_id == user.id)
        fq = fq.filter(UserFeedback.user_id == user.id)
    else:
        tq = tq.filter(SupportTicket.session_token == sid, SupportTicket.user_id.is_(None))
        fq = fq.filter(UserFeedback.session_token == sid, UserFeedback.user_id.is_(None))

    tickets = [
        {
            "id": t.id,
            "ticket_code": t.ticket_code,
            "scheme_id": t.scheme_id,
            "contact_info": t.contact_info,
            "subject": t.subject,
            "comment": t.description,
            "status": t.status,
            "created_at": t.created_at.isoformat() if t.created_at else None,
        }
        for t in tq.order_by(SupportTicket.created_at.desc()).limit(25).all()
    ]
    for r in fq.order_by(UserFeedback.created_at.desc()).limit(25).all():
        tickets.append({
            "id": r.id,
            "ticket_code": f"TKT-FB-{r.id:04d}",
            "scheme_id": r.scheme_id,
            "contact_info": r.contact_info,
            "subject": "Human Assistance Request",
            "comment": r.comment,
            "status": r.status,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        })
    return {"tickets": tickets}


@router.delete("/conversations")
def delete_all_my_conversations(
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    q = db.query(ChatConversation)
    if user:
        q = q.filter(ChatConversation.user_id == user.id)
    else:
        q = q.filter(ChatConversation.session_token == sid, ChatConversation.user_id.is_(None))
    deleted_count = q.delete(synchronize_session=False)
    db.commit()
    return {"deleted_count": deleted_count}
