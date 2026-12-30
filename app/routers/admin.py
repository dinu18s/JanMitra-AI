import json
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import UPLOAD_DIR
from app.database import get_db
from app.models import (
    ApprovedInformationSource,
    AuditLog,
    ChatConversation,
    ConversationMessage,
    EligibilityCriterion,
    GovernmentScheme,
    RequiredDocument,
    SchemeCategory,
    ServiceCase,
    SupportedLanguage,
    SupportTicket,
    SystemErrorLog,
    User,
    UserFeedback,
)
from app.security import require_admin, sanitize_filename, write_audit_log
from app.services.notification_service import create_verified_scheme_notifications

router = APIRouter(prefix="/api/admin", tags=["Admin Dashboard"])


class SchemeCreateUpdateRequest(BaseModel):
    scheme_code: str = Field(min_length=2, max_length=40)
    title: str = Field(min_length=3, max_length=200)
    category_id: int
    state: str = "All India"
    target_audience: str = "All Citizens"
    description: str
    benefits: str
    application_procedure: str
    preparation_instructions: str = "Keep Aadhaar and supporting certificates ready."
    important_instructions: str = "Verify final details on official portal."
    official_url: str
    deadline_info: str = "Check official portal"
    deadline_verified: bool = False
    source_id: int
    last_verified_date: str = "2026-12-30"
    is_sample_demo: bool = True
    keywords: str = ""


class CriterionCreateRequest(BaseModel):
    field_name: str
    label: str
    operator: str = "in"
    expected_value: str
    question_prompt: str
    options: list[str] = []
    is_required: bool = True
    explanation: str


class RequiredDocCreateRequest(BaseModel):
    document_name: str
    is_mandatory: bool = True
    why_required: str
    what_it_is: str
    preparation_tip: str
    needs_verification: bool = False


class ApprovalActionRequest(BaseModel):
    status: str = Field(pattern="^(approved|rejected|pending)$")
    notify_subscribers: bool = True


class LanguageToggleRequest(BaseModel):
    is_enabled: bool


class UserStatusRequest(BaseModel):
    is_active: bool


class FeedbackStatusRequest(BaseModel):
    status: str = Field(pattern="^(open|reviewed|resolved)$")


@router.get("/overview")
def admin_overview(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    total_schemes = db.query(GovernmentScheme).count()
    approved_schemes = db.query(GovernmentScheme).filter(GovernmentScheme.verification_status == "approved").count()
    pending_schemes = db.query(GovernmentScheme).filter(GovernmentScheme.verification_status == "pending").count()
    total_users = db.query(User).count()
    total_convs = db.query(ChatConversation).count()
    total_msgs = db.query(ConversationMessage).count()
    total_cases = db.query(ServiceCase).count()
    avg_rating = db.query(func.avg(UserFeedback.rating)).filter(UserFeedback.rating.isnot(None)).scalar()
    open_assistance = db.query(UserFeedback).filter(UserFeedback.feedback_type == "human_assistance", UserFeedback.status == "open").count()
    unresolved_errors = db.query(SystemErrorLog).filter(SystemErrorLog.resolved.is_(False)).count()

    intent_rows = (
        db.query(ConversationMessage.intent, func.count(ConversationMessage.id))
        .filter(ConversationMessage.sender == "assistant", ConversationMessage.intent.isnot(None))
        .group_by(ConversationMessage.intent)
        .all()
    )

    return {
        "metrics": {
            "total_schemes": total_schemes,
            "approved_schemes": approved_schemes,
            "pending_schemes": pending_schemes,
            "total_users": total_users,
            "total_conversations": total_convs,
            "total_messages": total_msgs,
            "total_service_cases": total_cases,
            "average_rating": round(float(avg_rating), 2) if avg_rating else None,
            "open_human_assistance": open_assistance,
            "unresolved_errors": unresolved_errors,
            "intent_breakdown": {intent: count for intent, count in intent_rows},
        }
    }


@router.get("/schemes")
def admin_list_schemes(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    schemes = db.query(GovernmentScheme).order_by(GovernmentScheme.id.desc()).all()
    return {
        "schemes": [
            {
                "id": s.id,
                "scheme_code": s.scheme_code,
                "title": s.title,
                "category_id": s.category_id,
                "category_name": s.category.name if s.category else "",
                "state": s.state,
                "target_audience": s.target_audience,
                "official_url": s.official_url,
                "source_id": s.source_id,
                "source_title": s.source.title if s.source else "",
                "source_status": s.source.approval_status if s.source else "pending",
                "verification_status": s.verification_status,
                "last_verified_date": s.last_verified_date,
                "is_sample_demo": s.is_sample_demo,
            }
            for s in schemes
        ]
    }


@router.post("/schemes", status_code=status.HTTP_201_CREATED)
def admin_create_scheme(
    payload: SchemeCreateUpdateRequest,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if db.query(GovernmentScheme).filter(GovernmentScheme.scheme_code == payload.scheme_code).first():
        raise HTTPException(status_code=409, detail="Scheme code already exists.")
    source = db.query(ApprovedInformationSource).filter(ApprovedInformationSource.id == payload.source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Information source not found.")
    cat = db.query(SchemeCategory).filter(SchemeCategory.id == payload.category_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found.")

    slug_base = "".join(c if c.isalnum() else "-" for c in payload.title.lower()).strip("-")
    slug = f"{slug_base[:150]}-{payload.scheme_code.lower()}"
    scheme = GovernmentScheme(
        scheme_code=payload.scheme_code,
        title=payload.title,
        slug=slug,
        category_id=payload.category_id,
        state=payload.state,
        target_audience=payload.target_audience,
        description=payload.description,
        benefits=payload.benefits,
        application_procedure=payload.application_procedure,
        preparation_instructions=payload.preparation_instructions,
        important_instructions=payload.important_instructions,
        official_url=payload.official_url,
        deadline_info=payload.deadline_info,
        deadline_verified=payload.deadline_verified,
        source_id=payload.source_id,
        last_verified_date=payload.last_verified_date,
        verification_status="pending",  # Requires explicit admin approval before AI uses it
        is_sample_demo=payload.is_sample_demo,
        keywords=payload.keywords,
    )
    db.add(scheme)
    db.commit()
    db.refresh(scheme)
    write_audit_log(
        db,
        actor_user_id=admin.id,
        actor_role="admin",
        action="scheme_created",
        entity_type="government_scheme",
        entity_id=str(scheme.id),
        details={"scheme_code": scheme.scheme_code, "title": scheme.title},
        ip_address=request.client.host if request.client else None,
    )
    return {"id": scheme.id, "verification_status": scheme.verification_status}


@router.put("/schemes/{scheme_id}")
def admin_update_scheme(
    scheme_id: int,
    payload: SchemeCreateUpdateRequest,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    for field in [
        "scheme_code", "title", "category_id", "state", "target_audience", "description",
        "benefits", "application_procedure", "preparation_instructions", "important_instructions",
        "official_url", "deadline_info", "deadline_verified", "source_id", "last_verified_date",
        "is_sample_demo", "keywords",
    ]:
        setattr(scheme, field, getattr(payload, field))
    db.commit()
    write_audit_log(
        db,
        actor_user_id=admin.id,
        actor_role="admin",
        action="scheme_updated",
        entity_type="government_scheme",
        entity_id=str(scheme.id),
        details={"title": scheme.title},
        ip_address=request.client.host if request.client else None,
    )
    return {"updated": True, "id": scheme.id}


@router.delete("/schemes/{scheme_id}")
def admin_delete_scheme(
    scheme_id: int,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    title = scheme.title
    db.delete(scheme)
    db.commit()
    write_audit_log(
        db,
        actor_user_id=admin.id,
        actor_role="admin",
        action="scheme_deleted",
        entity_type="government_scheme",
        entity_id=str(scheme_id),
        details={"title": title},
        ip_address=request.client.host if request.client else None,
    )
    return {"deleted": True, "id": scheme_id}


@router.post("/schemes/{scheme_id}/verify")
def admin_verify_scheme(
    scheme_id: int,
    payload: ApprovalActionRequest,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    if payload.status == "approved" and scheme.source and scheme.source.approval_status != "approved":
        raise HTTPException(status_code=400, detail="Approve the linked information source before approving this scheme.")

    scheme.verification_status = payload.status
    scheme.last_verified_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    db.commit()

    notified = 0
    if payload.status == "approved" and payload.notify_subscribers:
        notified = create_verified_scheme_notifications(
            db, scheme, f"Verified scheme information updated on {scheme.last_verified_date}."
        )

    write_audit_log(
        db,
        actor_user_id=admin.id,
        actor_role="admin",
        action=f"scheme_{payload.status}",
        entity_type="government_scheme",
        entity_id=str(scheme.id),
        details={"notified_users": notified},
        ip_address=request.client.host if request.client else None,
    )
    return {"id": scheme.id, "verification_status": scheme.verification_status, "notified_users": notified}


@router.post("/schemes/{scheme_id}/criteria")
def admin_add_criterion(
    scheme_id: int,
    payload: CriterionCreateRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    crit = EligibilityCriterion(
        scheme_id=scheme.id,
        field_name=payload.field_name,
        label=payload.label,
        operator=payload.operator,
        expected_value=payload.expected_value,
        question_prompt=payload.question_prompt,
        options_json=json.dumps(payload.options),
        is_required=payload.is_required,
        explanation=payload.explanation,
    )
    db.add(crit)
    db.commit()
    db.refresh(crit)
    return {"id": crit.id}


@router.get("/schemes/{scheme_id}/details")
def admin_get_scheme_details(scheme_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    return {
        "scheme": {
            "id": scheme.id,
            "scheme_code": scheme.scheme_code,
            "title": scheme.title,
            "category_id": scheme.category_id,
            "state": scheme.state,
            "target_audience": scheme.target_audience,
            "description": scheme.description,
            "benefits": scheme.benefits,
            "application_procedure": scheme.application_procedure,
            "preparation_instructions": scheme.preparation_instructions,
            "important_instructions": scheme.important_instructions,
            "official_url": scheme.official_url,
            "deadline_info": scheme.deadline_info,
            "deadline_verified": scheme.deadline_verified,
            "source_id": scheme.source_id,
            "last_verified_date": scheme.last_verified_date,
            "verification_status": scheme.verification_status,
            "keywords": scheme.keywords,
        },
        "criteria": [
            {
                "id": c.id,
                "field_name": c.field_name,
                "label": c.label,
                "operator": c.operator,
                "expected_value": c.expected_value,
                "question_prompt": c.question_prompt,
                "is_required": c.is_required,
                "explanation": c.explanation,
            }
            for c in scheme.criteria
        ],
        "documents": [
            {
                "id": d.id,
                "document_name": d.document_name,
                "is_mandatory": d.is_mandatory,
                "why_required": d.why_required,
                "what_it_is": d.what_it_is,
                "preparation_tip": d.preparation_tip,
            }
            for d in scheme.required_documents
        ],
    }


@router.put("/criteria/{criterion_id}")
def admin_update_criterion(
    criterion_id: int,
    payload: CriterionCreateRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    crit = db.query(EligibilityCriterion).filter(EligibilityCriterion.id == criterion_id).first()
    if not crit:
        raise HTTPException(status_code=404, detail="Criterion not found.")
    crit.field_name = payload.field_name
    crit.label = payload.label
    crit.operator = payload.operator
    crit.expected_value = payload.expected_value
    crit.question_prompt = payload.question_prompt
    crit.options_json = json.dumps(payload.options)
    crit.is_required = payload.is_required
    crit.explanation = payload.explanation
    db.commit()
    return {"updated": True, "id": crit.id}


@router.delete("/criteria/{criterion_id}")
def admin_delete_criterion(criterion_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    crit = db.query(EligibilityCriterion).filter(EligibilityCriterion.id == criterion_id).first()
    if not crit:
        raise HTTPException(status_code=404, detail="Criterion not found.")
    db.delete(crit)
    db.commit()
    return {"deleted": True, "id": criterion_id}


@router.delete("/documents/{doc_id}")
def admin_delete_required_doc(doc_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    doc = db.query(RequiredDocument).filter(RequiredDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    db.delete(doc)
    db.commit()
    return {"deleted": True, "id": doc_id}


@router.post("/schemes/{scheme_id}/documents")
def admin_add_required_doc(
    scheme_id: int,
    payload: RequiredDocCreateRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    doc = RequiredDocument(
        scheme_id=scheme.id,
        document_name=payload.document_name,
        is_mandatory=payload.is_mandatory,
        why_required=payload.why_required,
        what_it_is=payload.what_it_is,
        preparation_tip=payload.preparation_tip,
        needs_verification=payload.needs_verification,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return {"id": doc.id}


@router.get("/sources")
def admin_list_sources(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    sources = db.query(ApprovedInformationSource).order_by(ApprovedInformationSource.id.desc()).all()
    return {
        "sources": [
            {
                "id": s.id,
                "title": s.title,
                "source_type": s.source_type,
                "publisher": s.publisher,
                "source_url": s.source_url,
                "document_path": s.document_path,
                "approval_status": s.approval_status,
                "is_sample_demo": s.is_sample_demo,
                "created_at": s.created_at.isoformat() if s.created_at else None,
            }
            for s in sources
        ]
    }


@router.post("/sources/upload")
async def admin_upload_source_document(
    request: Request,
    title: str = Form(...),
    publisher: str = Form(...),
    source_url: str = Form(""),
    extracted_text: str = Form(""),
    file: Optional[UploadFile] = File(default=None),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    saved_path = None
    doc_text = extracted_text.strip()
    if file and file.filename:
        safe_name = f"{int(datetime.now().timestamp())}_{sanitize_filename(file.filename)}"
        dest = UPLOAD_DIR / safe_name
        content = await file.read()
        dest.write_bytes(content)
        saved_path = str(dest)
        if not doc_text and safe_name.lower().endswith((".txt", ".md", ".csv")):
            doc_text = content.decode("utf-8", errors="ignore")[:8000]

    src = ApprovedInformationSource(
        title=title.strip(),
        source_type="uploaded_document" if saved_path else "official_portal",
        publisher=publisher.strip(),
        source_url=source_url.strip() or None,
        document_path=saved_path,
        extracted_text=doc_text or title,
        approval_status="pending",
        is_sample_demo=True,
    )
    db.add(src)
    db.commit()
    db.refresh(src)
    write_audit_log(
        db,
        actor_user_id=admin.id,
        actor_role="admin",
        action="source_uploaded",
        entity_type="approved_information_source",
        entity_id=str(src.id),
        details={"title": src.title, "has_file": bool(saved_path)},
        ip_address=request.client.host if request.client else None,
    )
    return {"id": src.id, "approval_status": src.approval_status}


@router.post("/sources/{source_id}/approve")
def admin_approve_source(
    source_id: int,
    payload: ApprovalActionRequest,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    src = db.query(ApprovedInformationSource).filter(ApprovedInformationSource.id == source_id).first()
    if not src:
        raise HTTPException(status_code=404, detail="Source not found.")
    src.approval_status = payload.status
    if payload.status == "approved" and admin.admin_profile:
        src.approved_by = admin.admin_profile.id
        src.approved_at = datetime.now(timezone.utc)
    db.commit()
    write_audit_log(
        db,
        actor_user_id=admin.id,
        actor_role="admin",
        action=f"source_{payload.status}",
        entity_type="approved_information_source",
        entity_id=str(src.id),
        details={"title": src.title},
        ip_address=request.client.host if request.client else None,
    )
    return {"id": src.id, "approval_status": src.approval_status}


@router.get("/languages")
def admin_list_languages(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    langs = db.query(SupportedLanguage).all()
    return {
        "languages": [
            {"id": l.id, "code": l.code, "name": l.name, "native_name": l.native_name, "voice_locale": l.voice_locale, "is_enabled": l.is_enabled}
            for l in langs
        ]
    }


@router.patch("/languages/{lang_id}")
def admin_toggle_language(
    lang_id: int,
    payload: LanguageToggleRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    lang = db.query(SupportedLanguage).filter(SupportedLanguage.id == lang_id).first()
    if not lang:
        raise HTTPException(status_code=404, detail="Language not found.")
    lang.is_enabled = payload.is_enabled
    db.commit()
    return {"id": lang.id, "code": lang.code, "is_enabled": lang.is_enabled}


@router.get("/users")
def admin_list_users(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.id.desc()).all()
    return {
        "users": [
            {
                "id": u.id,
                "full_name": u.full_name,
                "email": u.email,
                "role": u.role,
                "preferred_language": u.preferred_language,
                "state": u.state,
                "is_active": u.is_active,
                "consent_given": u.consent_given,
            }
            for u in users
        ]
    }


@router.patch("/users/{user_id}")
def admin_toggle_user(
    user_id: int,
    payload: UserStatusRequest,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found.")
    u.is_active = payload.is_active
    db.commit()
    write_audit_log(
        db,
        actor_user_id=admin.id,
        actor_role="admin",
        action="user_status_changed",
        entity_type="user",
        entity_id=str(u.id),
        details={"is_active": u.is_active},
        ip_address=request.client.host if request.client else None,
    )
    return {"id": u.id, "is_active": u.is_active}


@router.get("/feedback")
def admin_list_feedback(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    items = db.query(UserFeedback).order_by(UserFeedback.created_at.desc()).limit(100).all()
    return {
        "feedback": [
            {
                "id": f.id,
                "feedback_type": f.feedback_type,
                "rating": f.rating,
                "comment": f.comment,
                "contact_info": f.contact_info,
                "scheme_id": f.scheme_id,
                "status": f.status,
                "created_at": f.created_at.isoformat() if f.created_at else None,
            }
            for f in items
        ]
    }


@router.patch("/feedback/{fb_id}")
def admin_update_feedback(
    fb_id: int,
    payload: FeedbackStatusRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    fb = db.query(UserFeedback).filter(UserFeedback.id == fb_id).first()
    if not fb:
        raise HTTPException(status_code=404, detail="Feedback record not found.")
    fb.status = payload.status
    db.commit()
    return {"id": fb.id, "status": fb.status}


@router.get("/logs")
def admin_logs(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    audits = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(100).all()
    errors = db.query(SystemErrorLog).order_by(SystemErrorLog.created_at.desc()).limit(50).all()
    return {
        "audit_logs": [
            {
                "id": a.id,
                "actor_role": a.actor_role,
                "action": a.action,
                "entity_type": a.entity_type,
                "entity_id": a.entity_id,
                "details": a.details_json,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in audits
        ],
        "error_logs": [
            {
                "id": e.id,
                "endpoint": e.endpoint,
                "severity": e.severity,
                "message": e.message,
                "resolved": e.resolved,
                "created_at": e.created_at.isoformat() if e.created_at else None,
            }
            for e in errors
        ],
    }


@router.get("/ai-evaluation")
def admin_ai_evaluation(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    assistant_msgs = db.query(ConversationMessage).filter(ConversationMessage.sender == "assistant").all()
    user_msgs = db.query(ConversationMessage).filter(ConversationMessage.sender == "user").all()
    total_assistant = len(assistant_msgs)
    grounded_count = sum(1 for m in assistant_msgs if m.sources_json and m.sources_json != "[]")
    refusal_count = sum(1 for m in assistant_msgs if m.intent in ("unsupported_scheme", "out_of_scope"))
    noise_count = sum(1 for m in assistant_msgs if m.intent == "noise_clarification")
    corrected_count = sum(1 for m in user_msgs if m.was_corrected)
    lang_dist: dict[str, int] = {}
    for m in user_msgs:
        lang_dist[m.language] = lang_dist.get(m.language, 0) + 1

    ratings = [r.rating for r in db.query(UserFeedback).filter(UserFeedback.rating.isnot(None)).all()]
    inaccuracy_reports = db.query(UserFeedback).filter(UserFeedback.feedback_type == "incorrect_info").count()

    return {
        "evaluation": {
            "total_assistant_turns": total_assistant,
            "total_user_turns": len(user_msgs),
            "grounded_with_sources_count": grounded_count,
            "grounded_rate_pct": round((grounded_count / total_assistant) * 100, 1) if total_assistant else 0.0,
            "safe_refusal_count": refusal_count,
            "noise_clarification_count": noise_count,
            "transcript_corrections_count": corrected_count,
            "average_user_rating": round(sum(ratings) / len(ratings), 2) if ratings else None,
            "rating_count": len(ratings),
            "inaccuracy_reports_count": inaccuracy_reports,
            "language_distribution": lang_dist,
        }
    }


class CategoryCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str = ""
    icon: str = "shield"
    display_order: int = 10


class TicketStatusUpdateRequest(BaseModel):
    status: str = Field(pattern="^(open|in_progress|resolved)$")
    admin_notes: Optional[str] = None


@router.get("/categories")
def admin_list_categories(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    cats = db.query(SchemeCategory).order_by(SchemeCategory.display_order.asc()).all()
    return {
        "categories": [
            {"id": c.id, "name": c.name, "slug": c.slug, "description": c.description, "icon": c.icon, "display_order": c.display_order}
            for c in cats
        ]
    }


@router.post("/categories", status_code=status.HTTP_201_CREATED)
def admin_create_category(
    payload: CategoryCreateRequest,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    slug = "".join(ch if ch.isalnum() else "-" for ch in payload.name.lower()).strip("-")
    if db.query(SchemeCategory).filter((SchemeCategory.name == payload.name.strip()) | (SchemeCategory.slug == slug)).first():
        raise HTTPException(status_code=409, detail="Category already exists.")
    cat = SchemeCategory(name=payload.name.strip(), slug=slug, description=payload.description.strip(), icon=payload.icon, display_order=payload.display_order)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    write_audit_log(db, actor_user_id=admin.id, actor_role="admin", action="category_created", entity_type="scheme_category", entity_id=str(cat.id), details={"name": cat.name}, ip_address=request.client.host if request.client else None)
    return {"id": cat.id, "name": cat.name, "slug": cat.slug}


@router.put("/categories/{cat_id}")
def admin_update_category(cat_id: int, payload: CategoryCreateRequest, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    cat = db.query(SchemeCategory).filter(SchemeCategory.id == cat_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found.")
    cat.name = payload.name.strip()
    cat.description = payload.description.strip()
    cat.icon = payload.icon
    cat.display_order = payload.display_order
    db.commit()
    return {"updated": True, "id": cat.id}


@router.delete("/categories/{cat_id}")
def admin_delete_category(cat_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    cat = db.query(SchemeCategory).filter(SchemeCategory.id == cat_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found.")
    if cat.schemes:
        raise HTTPException(status_code=400, detail="Cannot delete category that has schemes assigned.")
    db.delete(cat)
    db.commit()
    return {"deleted": True, "id": cat_id}


@router.get("/tickets")
def admin_list_support_tickets(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rows = db.query(SupportTicket).order_by(SupportTicket.created_at.desc()).limit(100).all()
    return {
        "tickets": [
            {
                "id": t.id,
                "ticket_code": t.ticket_code,
                "contact_info": t.contact_info,
                "subject": t.subject,
                "description": t.description,
                "status": t.status,
                "admin_notes": t.admin_notes,
                "created_at": t.created_at.isoformat() if t.created_at else None,
            }
            for t in rows
        ]
    }


@router.patch("/tickets/{ticket_id}")
def admin_update_support_ticket(
    ticket_id: int,
    payload: TicketStatusUpdateRequest,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    t = db.query(SupportTicket).filter(SupportTicket.id == ticket_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="Support ticket not found.")
    t.status = payload.status
    if payload.admin_notes is not None:
        t.admin_notes = payload.admin_notes
    db.commit()
    write_audit_log(db, actor_user_id=admin.id, actor_role="admin", action="support_ticket_updated", entity_type="support_ticket", entity_id=str(t.id), details={"ticket_code": t.ticket_code, "status": t.status}, ip_address=request.client.host if request.client else None)
    return {"id": t.id, "ticket_code": t.ticket_code, "status": t.status}
