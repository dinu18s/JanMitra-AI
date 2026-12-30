import base64
import json
import re
from typing import Any, Optional
import httpx
from fastapi import APIRouter, Depends, File, HTTPException, Request, Response, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import settings

from app.database import get_db
from app.models import GovernmentScheme, ServiceCase, User, UserChecklist
from app.security import get_current_user, get_session_token
from app.services.checklist_service import VALID_STATUSES, generate_or_sync_checklist
from app.services.eligibility_engine import evaluate_eligibility, get_scheme_questions
from app.services.notification_service import ensure_checklist_reminder_notification
from app.services.pdf_service import (
    build_application_guidance_pdf,
    build_case_file_pdf,
    build_checklist_pdf,
)
from app.services.rag_service import get_approved_schemes_query, search_approved_schemes

router = APIRouter(prefix="/api", tags=["Eligibility, Checklists & PDFs"])


class EligibilityEvalRequest(BaseModel):
    scheme_id: Optional[int] = None
    profile: dict[str, Any]
    conversation_id: Optional[int] = None


class ChecklistGenerateRequest(BaseModel):
    scheme_id: int
    case_id: Optional[int] = None


class ChecklistItemUpdateRequest(BaseModel):
    status: str
    notes: Optional[str] = None


def _recommend_schemes_for_profile(db: Session, profile: dict[str, Any]) -> list[dict[str, Any]]:
    terms = []
    if profile.get("student_status") == "enrolled" or profile.get("occupation") == "student":
        terms.append("scholarship student college")
    if profile.get("occupation") == "farmer" or profile.get("land_holding") == "yes":
        terms.append("farmer kisan crop")
    if profile.get("age_group") == "60_plus":
        terms.append("senior citizen pension")
    if profile.get("occupation") == "unemployed":
        terms.append("employment job skill")
    query = " ".join(terms)
    hits = search_approved_schemes(db, query=query, limit=5)
    recs = []
    for h in hits:
        res = evaluate_eligibility(h["scheme"], profile)
        recs.append({
            "scheme_id": h["scheme"].id,
            "title": h["scheme"].title,
            "category": h["scheme"].category.name if h["scheme"].category else "",
            "status": res["status"],
            "status_label": res["status_label"],
            "official_url": h["scheme"].official_url,
        })
    return recs


@router.get("/eligibility/questions")
def get_questions(scheme_id: Optional[int] = None, db: Session = Depends(get_db)):
    if scheme_id:
        scheme = get_approved_schemes_query(db).filter(GovernmentScheme.id == scheme_id).first()
        if not scheme:
            raise HTTPException(status_code=404, detail="Approved scheme not found.")
        return {"scheme_id": scheme.id, "scheme_title": scheme.title, "questions": get_scheme_questions(scheme)}

    # Generic smart recommendation questions when no scheme is selected yet
    return {
        "scheme_id": None,
        "scheme_title": "Smart Scheme Discovery",
        "questions": [
            {"field_name": "age_group", "label": "Age Group", "prompt": "What is your age group?", "options": ["under_18", "18-25", "26-40", "41-59", "60_plus"], "is_required": True, "explanation": "Helps match student, youth, or senior citizen schemes."},
            {"field_name": "state", "label": "State / UT", "prompt": "Which state do you live or study in?", "options": ["Telangana", "Andhra Pradesh", "Tamil Nadu", "Karnataka", "Maharashtra", "Kerala", "West Bengal", "Uttar Pradesh", "Other"], "is_required": True, "explanation": "Identifies central and state-level eligibility."},
            {"field_name": "occupation", "label": "Occupation", "prompt": "What is your primary occupation or status?", "options": ["student", "farmer", "unemployed", "salaried", "business", "senior_retired", "other"], "is_required": True, "explanation": "Matches targeted welfare categories."},
            {"field_name": "education_level", "label": "Education Level", "prompt": "What is your current or highest education level?", "options": ["school", "intermediate", "diploma", "btech", "undergraduate", "postgraduate"], "is_required": False, "explanation": "Required for scholarships and skill programs."},
            {"field_name": "income_category", "label": "Annual Household Income", "prompt": "What is your approximate annual household income?", "options": ["bpl", "below_1l", "below_2.5l", "2.5l_to_5l", "5l_to_8l", "above_8l"], "is_required": False, "explanation": "Used only when published scheme guidelines specify income limits."},
        ],
    }


@router.post("/eligibility/evaluate")
def evaluate_scheme_eligibility(
    payload: EligibilityEvalRequest,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    if not payload.scheme_id:
        recommendations = _recommend_schemes_for_profile(db, payload.profile)
        return {"mode": "smart_recommendations", "recommendations": recommendations}

    scheme = get_approved_schemes_query(db).filter(GovernmentScheme.id == payload.scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Approved scheme not found.")

    result = evaluate_eligibility(scheme, payload.profile)
    recommendations = _recommend_schemes_for_profile(db, payload.profile)

    case = ServiceCase(
        user_id=user.id if user else None,
        session_token=sid,
        scheme_id=scheme.id,
        conversation_id=payload.conversation_id,
        collected_profile_json=json.dumps(payload.profile, ensure_ascii=False),
        eligibility_status=result["status"],
        matched_criteria_json=json.dumps(result["matched_criteria"], ensure_ascii=False),
        unverified_criteria_json=json.dumps(result["unverified_criteria"] + result["mismatched_criteria"], ensure_ascii=False),
        missing_fields_json=json.dumps(result["missing_fields"], ensure_ascii=False),
        recommended_action=result["recommended_action"],
    )
    db.add(case)
    db.flush()
    case.case_reference = f"JM-CASE-{case.id:04d}"
    db.commit()
    db.refresh(case)

    checklist = generate_or_sync_checklist(db, scheme=scheme, session_token=sid, user_id=user.id if user else None, case_id=case.id)
    if user:
        ensure_checklist_reminder_notification(db, user.id, scheme)

    return {
        "case_id": case.id,
        "case_reference": case.case_reference,
        "evaluation": result,
        "recommendations": recommendations,
        "checklist": [
            {
                "id": item.id,
                "document_id": item.document_id,
                "document_name": item.document_name,
                "status": item.status,
                "is_mandatory": item.document.is_mandatory if item.document else True,
                "why_required": item.document.why_required if item.document else "",
                "preparation_tip": item.document.preparation_tip if item.document else "",
            }
            for item in checklist
        ],
    }


@router.post("/eligibility/check")
def check_eligibility_alias(
    payload: EligibilityEvalRequest,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return evaluate_scheme_eligibility(payload=payload, request=request, user=user, db=db)


@router.post("/checklist/generate")
@router.post("/checklists/generate")
def generate_checklist(
    payload: ChecklistGenerateRequest,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    scheme = get_approved_schemes_query(db).filter(GovernmentScheme.id == payload.scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Approved scheme not found.")
    items = generate_or_sync_checklist(db, scheme=scheme, session_token=sid, user_id=user.id if user else None, case_id=payload.case_id)
    if user:
        ensure_checklist_reminder_notification(db, user.id, scheme)
    return {
        "scheme_id": scheme.id,
        "scheme_title": scheme.title,
        "items": [
            {
                "id": item.id,
                "document_id": item.document_id,
                "document_name": item.document_name,
                "status": item.status,
                "notes": item.notes or "",
                "is_mandatory": item.document.is_mandatory if item.document else True,
                "why_required": item.document.why_required if item.document else "",
                "what_it_is": item.document.what_it_is if item.document else "",
                "preparation_tip": item.document.preparation_tip if item.document else "",
            }
            for item in items
        ],
    }


@router.patch("/checklists/items/{item_id}")
def update_checklist_item(
    item_id: int,
    payload: ChecklistItemUpdateRequest,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {', '.join(sorted(VALID_STATUSES))}")
    sid = get_session_token(request)
    item = db.query(UserChecklist).filter(UserChecklist.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Checklist item not found.")
    if user:
        if item.user_id and item.user_id != user.id:
            raise HTTPException(status_code=403, detail="Not authorized to modify another user's checklist.")
    elif item.user_id or item.session_token != sid:
        raise HTTPException(status_code=403, detail="Not authorized.")

    item.status = payload.status
    if payload.notes is not None:
        item.notes = payload.notes
    db.commit()
    db.refresh(item)
    return {"id": item.id, "document_name": item.document_name, "status": item.status, "notes": item.notes}


@router.get("/schemes/{scheme_id}/checklist-pdf")
def download_checklist_pdf(
    scheme_id: int,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    scheme = get_approved_schemes_query(db).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Approved scheme not found.")
    items = generate_or_sync_checklist(db, scheme=scheme, session_token=sid, user_id=user.id if user else None)
    pdf_bytes, _ = build_checklist_pdf(scheme, items)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="checklist_{scheme.scheme_code}.pdf"'},
    )


@router.get("/schemes/{scheme_id}/guidance-pdf")
def download_guidance_pdf(scheme_id: int, db: Session = Depends(get_db)):
    scheme = get_approved_schemes_query(db).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Approved scheme not found.")
    pdf_bytes, _ = build_application_guidance_pdf(scheme)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="application_guide_{scheme.scheme_code}.pdf"'},
    )


@router.get("/schemes/{scheme_id}/mock-summary")
def generate_mock_application_summary(
    scheme_id: int,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    scheme = get_approved_schemes_query(db).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Approved scheme not found.")
    items = generate_or_sync_checklist(db, scheme=scheme, session_token=sid, user_id=user.id if user else None)
    available = [i.document_name for i in items if i.status == "available"]
    pending = [i.document_name for i in items if i.status != "available"]
    return {
        "summary": {
            "scheme_title": scheme.title,
            "scheme_code": scheme.scheme_code,
            "official_portal": scheme.official_url,
            "applicant_name": user.full_name if user else "Guest Citizen",
            "state": user.state if user else "To be confirmed on official portal",
            "documents_ready": available,
            "documents_pending": pending,
            "submission_status": "PREPARATION SUMMARY ONLY — NOT SUBMITTED TO GOVERNMENT PORTAL",
            "next_step": f"Open {scheme.official_url} and upload the prepared documents directly.",
        }
    }


@router.get("/cases/{case_id}/pdf")
def download_case_file_pdf(
    case_id: int,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    case = db.query(ServiceCase).filter(ServiceCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Service case not found.")
    if user:
        if case.user_id and case.user_id != user.id and user.role != "admin":
            raise HTTPException(status_code=403, detail="Not authorized.")
    elif case.user_id or case.session_token != sid:
        raise HTTPException(status_code=403, detail="Not authorized.")

    scheme = get_approved_schemes_query(db).filter(GovernmentScheme.id == case.scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Associated approved scheme not found.")

    profile = json.loads(case.collected_profile_json or "{}")
    matched = json.loads(case.matched_criteria_json or "[]")
    missing = json.loads(case.missing_fields_json or "[]")
    checklist = generate_or_sync_checklist(db, scheme=scheme, session_token=sid, user_id=case.user_id, case_id=case.id)

    pdf_bytes, out_path = build_case_file_pdf(case, scheme, profile, matched, missing, checklist)
    case.pdf_report_path = out_path
    db.commit()

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="service_readiness_case_{case.id}.pdf"'},
    )


def _analyze_extracted_doc_text(text: str) -> dict[str, Any]:
    lowered = text.lower()
    detected_type = "Unknown / Supporting Document"
    if "aadhaar" in lowered or re.search(r"\b\d{4}\s?\d{4}\s?\d{4}\b", text):
        detected_type = "Aadhaar Card"
    elif "income" in lowered and ("certificate" in lowered or "tehsildar" in lowered or "mro" in lowered):
        detected_type = "Income Certificate"
    elif "bonafide" in lowered or "study certificate" in lowered or "enrolled" in lowered:
        detected_type = "Study / Bonafide Certificate"
    elif "ifsc" in lowered or "passbook" in lowered or "account" in lowered:
        detected_type = "Bank Account Passbook"

    hints = []
    if re.search(r"\b[A-Z]{4}0[A-Z0-9]{6}\b", text):
        hints.append("IFSC code pattern detected")
    if re.search(r"\b\d{4}\s?\d{4}\s?\d{4}\b", text):
        hints.append("12-digit ID format detected (masked for privacy)")
    if "valid" in lowered or "2026" in lowered or "2025" in lowered:
        hints.append("Date/validity marker found")

    return {
        "detected_document_type": detected_type,
        "verification_hints": hints,
        "extracted_preview": text[:600],
    }


@router.post("/documents/ocr")
async def ocr_document_assistant(file: UploadFile = File(...)):
    """Extracts text from uploaded citizen documents without fabricating results if OCR API is unconfigured."""
    filename = (file.filename or "document").lower()
    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File size exceeds 5 MB limit.")

    if filename.endswith((".txt", ".md", ".csv")):
        text = content.decode("utf-8", errors="ignore").strip()
        if not text:
            return {"available": True, "analysis": {"detected_document_type": "Empty text file", "verification_hints": [], "extracted_preview": ""}}
        return {"available": True, "filename": file.filename, "analysis": _analyze_extracted_doc_text(text)}

    # Binary images / PDFs require configured Gemini Vision API
    if settings.LLM_API_KEY and settings.LLM_PROVIDER == "gemini":
        mime = file.content_type or ("application/pdf" if filename.endswith(".pdf") else "image/png")
        b64 = base64.b64encode(content).decode("ascii")
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.LLM_MODEL}:generateContent?key={settings.LLM_API_KEY}"
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(url, json={
                    "contents": [{
                        "parts": [
                            {"text": "Identify the Indian citizen document type (e.g. Aadhaar, Income Certificate, Bonafide Certificate, Bank Passbook), list any missing stamp/signature warnings, and summarize visible non-sensitive fields concisely."},
                            {"inline_data": {"mime_type": mime, "data": b64}},
                        ]
                    }]
                })
                if resp.status_code == 200:
                    extracted = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                    return {"available": True, "filename": file.filename, "analysis": _analyze_extracted_doc_text(extracted)}
        except Exception as exc:
            return {
                "available": False,
                "reason": f"OCR API call failed ({exc}). Please verify LLM_API_KEY or enter details manually.",
            }

    return {
        "available": False,
        "reason": "Image/PDF OCR is currently unavailable because no Vision/OCR API key (LLM_API_KEY with LLM_PROVIDER=gemini) is configured on the backend. Upload a .txt text sample or configure LLM_API_KEY in .env.",
    }


class CreateCaseRequest(BaseModel):
    scheme_id: int
    profile: dict[str, Any] = {}
    conversation_id: Optional[int] = None


class PdfReportRequest(BaseModel):
    case_id: Optional[int] = None
    scheme_id: Optional[int] = None
    report_type: str = "case_file"  # case_file, checklist, guidance


@router.post("/cases")
def create_service_case(
    payload: CreateCaseRequest,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return evaluate_scheme_eligibility(
        payload=EligibilityEvalRequest(
            scheme_id=payload.scheme_id,
            profile=payload.profile,
            conversation_id=payload.conversation_id,
        ),
        request=request,
        user=user,
        db=db,
    )


@router.get("/cases")
def list_service_cases(
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    q = db.query(ServiceCase)
    if user:
        q = q.filter(ServiceCase.user_id == user.id)
    else:
        q = q.filter(ServiceCase.session_token == sid, ServiceCase.user_id.is_(None))
    rows = q.order_by(ServiceCase.updated_at.desc()).limit(25).all()
    return {
        "cases": [
            {
                "id": sc.id,
                "case_reference": sc.case_reference or f"JM-CASE-{sc.id:04d}",
                "scheme_id": sc.scheme_id,
                "scheme_title": sc.scheme.title if sc.scheme else "",
                "eligibility_status": sc.eligibility_status,
                "recommended_action": sc.recommended_action,
                "pdf_url": f"/api/cases/{sc.id}/pdf",
                "created_at": sc.created_at.isoformat() if sc.created_at else None,
            }
            for sc in rows
        ]
    }


@router.post("/reports/pdf")
def generate_pdf_report(
    payload: PdfReportRequest,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.case_id:
        return download_case_file_pdf(case_id=payload.case_id, request=request, user=user, db=db)
    if payload.scheme_id:
        if payload.report_type == "checklist":
            return download_checklist_pdf(scheme_id=payload.scheme_id, request=request, user=user, db=db)
        if payload.report_type == "guidance":
            return download_guidance_pdf(scheme_id=payload.scheme_id, db=db)
        # Create a case on the fly if report_type == case_file with scheme_id only
        created = create_service_case(
            payload=CreateCaseRequest(scheme_id=payload.scheme_id, profile={}),
            request=request,
            user=user,
            db=db,
        )
        return download_case_file_pdf(case_id=created["case_id"], request=request, user=user, db=db)
    raise HTTPException(status_code=400, detail="Either case_id or scheme_id is required.")
