from pathlib import Path
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import GovernmentScheme, Notification, SavedScheme, SchemeCategory, SupportedLanguage, User
from app.security import get_current_user
from app.services.rag_service import get_approved_schemes_query

TEMPLATES_DIR = Path(__file__).resolve().parent.parent.parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

router = APIRouter(tags=["Web Pages"])


def _base_ctx(request: Request, db: Session, user: Optional[User], page_name: str, page_title: str) -> dict:
    langs = db.query(SupportedLanguage).filter(SupportedLanguage.is_enabled.is_(True)).all()
    cats = db.query(SchemeCategory).order_by(SchemeCategory.display_order.asc()).all()
    unread_notifs = 0
    if user:
        unread_notifs = db.query(Notification).filter(Notification.user_id == user.id, Notification.is_read.is_(False)).count()
    return {
        "request": request,
        "user": user,
        "page_name": page_name,
        "page_title": f"{page_title} — AI for Citizen",
        "languages": langs,
        "categories": cats,
        "unread_notifs": unread_notifs,
        "current_lang": request.cookies.get("lang") or (user.preferred_language if user else "en"),
    }


@router.get("/", response_class=HTMLResponse)
def page_home(request: Request, user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)):
    ctx = _base_ctx(request, db, user, "home", "Home")
    popular = get_approved_schemes_query(db).order_by(GovernmentScheme.popularity_score.desc()).limit(6).all()
    ctx["popular_schemes"] = popular
    return templates.TemplateResponse(request, "home.html", ctx)


@router.get("/assistant", response_class=HTMLResponse)
def page_assistant(request: Request, scheme_id: Optional[int] = None, conversation_id: Optional[int] = None, q: str = "", user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)):
    ctx = _base_ctx(request, db, user, "assistant", "AI Voice Assistant")
    ctx["initial_scheme_id"] = scheme_id
    ctx["initial_conversation_id"] = conversation_id
    ctx["initial_query"] = q
    ctx["approved_schemes"] = get_approved_schemes_query(db).order_by(GovernmentScheme.popularity_score.desc()).all()
    return templates.TemplateResponse(request, "assistant.html", ctx)


@router.get("/schemes", response_class=HTMLResponse)
def page_schemes(request: Request, q: str = "", category: str = "", state: str = "", user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)):
    ctx = _base_ctx(request, db, user, "schemes", "Explore Government Schemes")
    ctx["initial_q"] = q
    ctx["initial_category"] = category
    ctx["initial_state"] = state
    return templates.TemplateResponse(request, "schemes.html", ctx)


@router.get("/schemes/{scheme_id}", response_class=HTMLResponse)
def page_scheme_detail(scheme_id: int, request: Request, user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)):
    scheme = get_approved_schemes_query(db).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Approved government scheme not found.")
    is_saved = False
    if user:
        is_saved = db.query(SavedScheme).filter(SavedScheme.user_id == user.id, SavedScheme.scheme_id == scheme.id).first() is not None
    ctx = _base_ctx(request, db, user, "scheme_detail", scheme.title)
    ctx["scheme"] = scheme
    ctx["is_saved"] = is_saved
    return templates.TemplateResponse(request, "scheme_detail.html", ctx)


@router.get("/eligibility", response_class=HTMLResponse)
def page_eligibility(request: Request, scheme_id: Optional[int] = None, user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)):
    ctx = _base_ctx(request, db, user, "eligibility", "Eligibility Guidance")
    ctx["approved_schemes"] = get_approved_schemes_query(db).order_by(GovernmentScheme.popularity_score.desc()).all()
    ctx["selected_scheme_id"] = scheme_id
    return templates.TemplateResponse(request, "eligibility.html", ctx)


@router.get("/checklist", response_class=HTMLResponse)
def page_checklist(request: Request, scheme_id: Optional[int] = None, user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)):
    ctx = _base_ctx(request, db, user, "checklist", "Document Checklist")
    schemes = get_approved_schemes_query(db).order_by(GovernmentScheme.popularity_score.desc()).all()
    ctx["approved_schemes"] = schemes
    ctx["selected_scheme_id"] = scheme_id or (schemes[0].id if schemes else None)
    return templates.TemplateResponse(request, "checklist.html", ctx)


@router.get("/application-guidance", response_class=HTMLResponse)
@router.get("/apply/{scheme_id}", response_class=HTMLResponse)
def page_application_guidance(request: Request, scheme_id: Optional[int] = None, user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)):
    ctx = _base_ctx(request, db, user, "application_guidance", "Application Guidance")
    schemes = get_approved_schemes_query(db).order_by(GovernmentScheme.popularity_score.desc()).all()
    ctx["approved_schemes"] = schemes
    selected = None
    if scheme_id:
        selected = next((s for s in schemes if s.id == scheme_id), None)
    if not selected and schemes:
        selected = schemes[0]
    ctx["scheme"] = selected
    return templates.TemplateResponse(request, "application_guidance.html", ctx)


@router.get("/dashboard", response_class=HTMLResponse)
def page_dashboard(request: Request, user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)):
    ctx = _base_ctx(request, db, user, "dashboard", "My Dashboard")
    return templates.TemplateResponse(request, "dashboard.html", ctx)


@router.get("/saved", response_class=HTMLResponse)
def page_saved(request: Request, user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)):
    ctx = _base_ctx(request, db, user, "saved", "Saved Schemes")
    saved_items = []
    if user:
        rows = db.query(SavedScheme).filter(SavedScheme.user_id == user.id).all()
        saved_items = [r.scheme for r in rows if r.scheme and r.scheme.verification_status == "approved"]
    ctx["saved_schemes"] = saved_items
    return templates.TemplateResponse(request, "saved_schemes.html", ctx)


@router.get("/about", response_class=HTMLResponse)
def page_about(request: Request, user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)):
    ctx = _base_ctx(request, db, user, "about", "About Us")
    return templates.TemplateResponse(request, "about.html", ctx)


@router.get("/contact", response_class=HTMLResponse)
def page_contact(request: Request, user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)):
    ctx = _base_ctx(request, db, user, "contact", "Contact and Help")
    ctx["approved_schemes"] = get_approved_schemes_query(db).all()
    return templates.TemplateResponse(request, "contact.html", ctx)


@router.get("/auth", response_class=HTMLResponse)
def page_auth(request: Request, user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)):
    ctx = _base_ctx(request, db, user, "auth", "Login & Registration")
    return templates.TemplateResponse(request, "auth.html", ctx)


@router.get("/admin", response_class=HTMLResponse)
def page_admin(request: Request, user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)):
    ctx = _base_ctx(request, db, user, "admin", "Admin Dashboard")
    if not user or user.role != "admin" or not user.admin_profile:
        return templates.TemplateResponse(request, "admin_denied.html", ctx, status_code=403)
    return templates.TemplateResponse(request, "admin.html", ctx)
