from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import GovernmentScheme, SavedScheme, SchemeCategory, SupportedLanguage, User
from app.security import get_current_user, require_authenticated_user
from app.services.rag_service import get_approved_schemes_query, search_approved_schemes

router = APIRouter(prefix="/api", tags=["Schemes & Reference Data"])


def serialize_scheme_summary(s: GovernmentScheme, is_saved: bool = False) -> dict:
    return {
        "id": s.id,
        "scheme_code": s.scheme_code,
        "title": s.title,
        "slug": s.slug,
        "category": {
            "id": s.category.id,
            "name": s.category.name,
            "slug": s.category.slug,
            "icon": s.category.icon,
        } if s.category else None,
        "state": s.state,
        "target_audience": s.target_audience,
        "description": s.description,
        "benefits": s.benefits,
        "official_url": s.official_url,
        "deadline_info": s.deadline_info,
        "deadline_verified": s.deadline_verified,
        "source_title": s.source.title if s.source else "",
        "source_publisher": s.source.publisher if s.source else "",
        "last_verified_date": s.last_verified_date,
        "verification_status": s.verification_status,
        "is_sample_demo": s.is_sample_demo,
        "popularity_score": s.popularity_score,
        "is_saved": is_saved,
    }


def serialize_scheme_full(s: GovernmentScheme, is_saved: bool = False) -> dict:
    data = serialize_scheme_summary(s, is_saved=is_saved)
    data.update({
        "application_procedure": s.application_procedure,
        "preparation_instructions": s.preparation_instructions,
        "important_instructions": s.important_instructions,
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
            for c in s.criteria
        ],
        "required_documents": [
            {
                "id": d.id,
                "document_name": d.document_name,
                "is_mandatory": d.is_mandatory,
                "why_required": d.why_required,
                "what_it_is": d.what_it_is,
                "preparation_tip": d.preparation_tip,
                "needs_verification": d.needs_verification,
            }
            for d in s.required_documents
        ],
    })
    return data


@router.get("/categories")
def list_categories(db: Session = Depends(get_db)):
    cats = db.query(SchemeCategory).order_by(SchemeCategory.display_order.asc()).all()
    return {
        "categories": [
            {"id": c.id, "name": c.name, "slug": c.slug, "description": c.description, "icon": c.icon}
            for c in cats
        ]
    }


@router.get("/languages")
def list_languages(db: Session = Depends(get_db)):
    langs = db.query(SupportedLanguage).filter(SupportedLanguage.is_enabled.is_(True)).all()
    return {
        "languages": [
            {"code": l.code, "name": l.name, "native_name": l.native_name, "voice_locale": l.voice_locale}
            for l in langs
        ]
    }


@router.get("/schemes")
def list_schemes(
    q: str = Query(default="", description="Natural language or keyword query"),
    category: str = Query(default="", description="Category slug"),
    state: str = Query(default="", description="State filter"),
    audience: str = Query(default="", description="Target audience filter"),
    sort: str = Query(default="relevance", pattern="^(relevance|popularity|newest|title)$"),
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_current_user),
):
    hits = search_approved_schemes(
        db,
        query=q,
        category_slug=category,
        state=state,
        audience=audience,
        sort_by=sort,
        limit=50,
    )
    saved_ids = set()
    if user:
        saved_ids = {r.scheme_id for r in db.query(SavedScheme).filter(SavedScheme.user_id == user.id).all()}

    return {
        "count": len(hits),
        "schemes": [
            {**serialize_scheme_summary(h["scheme"], is_saved=(h["scheme"].id in saved_ids)), "match_score": h["score"]}
            for h in hits
        ],
    }


@router.get("/schemes/search")
def search_schemes_endpoint(
    q: str = Query(default="", description="Natural language or keyword query"),
    category: str = Query(default="", description="Category slug"),
    state: str = Query(default="", description="State filter"),
    audience: str = Query(default="", description="Target audience filter"),
    sort: str = Query(default="relevance", pattern="^(relevance|popularity|newest|title)$"),
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_current_user),
):
    return list_schemes(q=q, category=category, state=state, audience=audience, sort=sort, db=db, user=user)


@router.get("/schemes/{scheme_id}")
def get_scheme_detail(
    scheme_id: int,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_current_user),
):
    scheme = get_approved_schemes_query(db).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Approved scheme not found.")
    is_saved = False
    if user:
        is_saved = db.query(SavedScheme).filter(SavedScheme.user_id == user.id, SavedScheme.scheme_id == scheme.id).first() is not None
    return {"scheme": serialize_scheme_full(scheme, is_saved=is_saved)}


@router.post("/schemes/{scheme_id}/save")
def toggle_save_scheme(
    scheme_id: int,
    user: User = Depends(require_authenticated_user),
    db: Session = Depends(get_db),
):
    scheme = get_approved_schemes_query(db).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Approved scheme not found.")
    existing = db.query(SavedScheme).filter(SavedScheme.user_id == user.id, SavedScheme.scheme_id == scheme.id).first()
    if existing:
        db.delete(existing)
        db.commit()
        return {"saved": False, "scheme_id": scheme.id}
    db.add(SavedScheme(user_id=user.id, scheme_id=scheme.id))
    db.commit()
    return {"saved": True, "scheme_id": scheme.id}
