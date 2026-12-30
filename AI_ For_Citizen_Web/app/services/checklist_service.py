from typing import Optional
from sqlalchemy.orm import Session

from app.models import GovernmentScheme, RequiredDocument, UserChecklist


VALID_STATUSES = {"available", "missing", "needs_verification"}


def generate_or_sync_checklist(
    db: Session,
    *,
    scheme: GovernmentScheme,
    session_token: str,
    user_id: Optional[int] = None,
    case_id: Optional[int] = None,
) -> list[UserChecklist]:
    existing_query = db.query(UserChecklist).filter(UserChecklist.scheme_id == scheme.id)
    if user_id:
        existing_query = existing_query.filter(UserChecklist.user_id == user_id)
    else:
        existing_query = existing_query.filter(UserChecklist.session_token == session_token, UserChecklist.user_id.is_(None))
    existing_items = existing_query.all()
    existing_by_doc_id = {item.document_id: item for item in existing_items if item.document_id}

    created_or_existing: list[UserChecklist] = []
    for doc in scheme.required_documents:
        if doc.id in existing_by_doc_id:
            item = existing_by_doc_id[doc.id]
            if case_id and not item.case_id:
                item.case_id = case_id
            created_or_existing.append(item)
        else:
            initial_status = "needs_verification" if doc.needs_verification else "missing"
            item = UserChecklist(
                case_id=case_id,
                user_id=user_id,
                session_token=session_token,
                scheme_id=scheme.id,
                document_id=doc.id,
                document_name=doc.document_name,
                status=initial_status,
                notes="",
            )
            db.add(item)
            created_or_existing.append(item)

    db.commit()
    for item in created_or_existing:
        db.refresh(item)
    return created_or_existing


def explain_document_for_citizen(doc: Optional[RequiredDocument], doc_name: str = "") -> dict[str, str]:
    if doc:
        return {
            "document_name": doc.document_name,
            "what_it_is": doc.what_it_is,
            "why_required": doc.why_required,
            "preparation_tip": doc.preparation_tip,
            "is_mandatory": "Mandatory" if doc.is_mandatory else "Optional / Situational",
        }
    key = doc_name.lower()
    if "aadhaar" in key:
        return {
            "document_name": doc_name or "Aadhaar Card",
            "what_it_is": "A 12-digit unique identity card issued by UIDAI.",
            "why_required": "Used to verify your identity, prevent duplicate applications, and route Direct Benefit Transfer (DBT) payments.",
            "preparation_tip": "Ensure your active mobile number is linked to Aadhaar for OTP verification.",
            "is_mandatory": "Mandatory in most citizen welfare schemes",
        }
    if "income" in key:
        return {
            "document_name": doc_name or "Income Certificate",
            "what_it_is": "An official certificate stating annual household income, issued by a Tehsildar/MRO/e-District office.",
            "why_required": "Confirms that your family income falls within published scholarship or welfare ceilings.",
            "preparation_tip": "Check validity (usually 1 financial year) and apply via your state e-Seva / MeeSeva / e-District portal if expired.",
            "is_mandatory": "Mandatory for income-based schemes",
        }
    if "bonafide" in key or "study" in key:
        return {
            "document_name": doc_name or "Study / Bonafide Certificate",
            "what_it_is": "An official letter issued by your school or college confirming your current course and academic year.",
            "why_required": "Proves active enrollment in an eligible institution for student scholarships.",
            "preparation_tip": "Request from your college administration office with roll number and academic year stated clearly.",
            "is_mandatory": "Mandatory for student schemes",
        }
    return {
        "document_name": doc_name or "Supporting Document",
        "what_it_is": "An official supporting record requested in the published scheme guidelines.",
        "why_required": "Helps the verifying authority confirm identity, residence, or scheme-specific eligibility.",
        "preparation_tip": "Keep both original copy and a clear PDF/JPEG scan under 2 MB ready before portal upload.",
        "is_mandatory": "Check published scheme guidelines",
    }
