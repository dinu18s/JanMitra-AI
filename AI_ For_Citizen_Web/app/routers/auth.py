import json
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.security import (
    check_rate_limit,
    create_access_token,
    decrypt_sensitive,
    encrypt_sensitive,
    get_current_user,
    hash_password,
    require_authenticated_user,
    verify_password,
    write_audit_log,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=4, max_length=180)
    password: str = Field(min_length=6, max_length=128)
    phone: Optional[str] = None
    preferred_language: str = "en"
    state: Optional[str] = None
    district: Optional[str] = None
    occupation: Optional[str] = None
    education_level: Optional[str] = None
    age_group: Optional[str] = None
    income_category: Optional[str] = None
    consent_given: bool = False


class LoginRequest(BaseModel):
    email: str
    password: str


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    preferred_language: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    occupation: Optional[str] = None
    education_level: Optional[str] = None
    age_group: Optional[str] = None
    income_category: Optional[str] = None
    consent_given: Optional[bool] = None
    accessibility_prefs: Optional[dict] = None


def _user_payload(user: User) -> dict:
    try:
        acc_prefs = json.loads(user.accessibility_prefs_json) if user.accessibility_prefs_json else {}
    except Exception:
        acc_prefs = {}
    return {
        "id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "phone": decrypt_sensitive(user.phone_encrypted),
        "preferred_language": user.preferred_language,
        "state": user.state,
        "district": user.district,
        "occupation": user.occupation,
        "education_level": user.education_level,
        "age_group": user.age_group,
        "income_category": decrypt_sensitive(user.income_category_encrypted),
        "consent_given": user.consent_given,
        "role": user.role,
        "accessibility_prefs": acc_prefs,
    }


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    check_rate_limit(request, bucket="auth", limit=30)
    if not payload.consent_given:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please confirm privacy consent before creating an account, or use Guest Mode without saving personal data.",
        )
    email = payload.email.strip().lower()
    if "@" not in email:
        raise HTTPException(status_code=400, detail="Please enter a valid email address.")
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    now = datetime.now(timezone.utc)
    user = User(
        full_name=payload.full_name.strip(),
        email=email,
        phone_encrypted=encrypt_sensitive(payload.phone.strip()) if payload.phone else None,
        password_hash=hash_password(payload.password),
        preferred_language=payload.preferred_language or "en",
        state=payload.state,
        district=payload.district,
        occupation=payload.occupation,
        education_level=payload.education_level,
        age_group=payload.age_group,
        income_category_encrypted=encrypt_sensitive(payload.income_category) if payload.income_category else None,
        consent_given=True,
        consent_timestamp=now,
        role="citizen",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.role)
    response.set_cookie(key="access_token", value=token, httponly=True, samesite="lax", max_age=60 * 60 * 24 * 7)
    write_audit_log(
        db,
        actor_user_id=user.id,
        actor_role=user.role,
        action="user_registered",
        entity_type="user",
        entity_id=str(user.id),
        details={"email": user.email},
        ip_address=request.client.host if request.client else None,
    )
    return {"access_token": token, "token_type": "bearer", "user": _user_payload(user)}


@router.post("/login")
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    check_rate_limit(request, bucket="auth", limit=30)
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email, User.is_active.is_(True)).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")

    token = create_access_token(user.id, user.role)
    response.set_cookie(key="access_token", value=token, httponly=True, samesite="lax", max_age=60 * 60 * 24 * 7)
    write_audit_log(
        db,
        actor_user_id=user.id,
        actor_role=user.role,
        action="user_login",
        entity_type="user",
        entity_id=str(user.id),
        details={"email": user.email},
        ip_address=request.client.host if request.client else None,
    )
    return {"access_token": token, "token_type": "bearer", "user": _user_payload(user)}


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("access_token")
    return {"message": "Logged out successfully."}


@router.get("/me")
def me(user: Optional[User] = Depends(get_current_user)):
    if not user:
        return {"authenticated": False, "guest_mode": True, "user": None}
    return {"authenticated": True, "guest_mode": False, "user": _user_payload(user)}


@router.put("/profile")
def update_profile(
    payload: ProfileUpdateRequest,
    user: User = Depends(require_authenticated_user),
    db: Session = Depends(get_db),
):
    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if payload.preferred_language is not None:
        user.preferred_language = payload.preferred_language
    if payload.state is not None:
        user.state = payload.state
    if payload.district is not None:
        user.district = payload.district
    if payload.occupation is not None:
        user.occupation = payload.occupation
    if payload.education_level is not None:
        user.education_level = payload.education_level
    if payload.age_group is not None:
        user.age_group = payload.age_group
    if payload.income_category is not None:
        user.income_category_encrypted = encrypt_sensitive(payload.income_category)
    if payload.consent_given is not None:
        user.consent_given = payload.consent_given
        if payload.consent_given and not user.consent_timestamp:
            user.consent_timestamp = datetime.now(timezone.utc)
    if payload.accessibility_prefs is not None:
        user.accessibility_prefs_json = json.dumps(payload.accessibility_prefs)
    db.commit()
    db.refresh(user)
    return {"user": _user_payload(user)}


@router.delete("/account")
def delete_account(
    request: Request,
    response: Response,
    user: User = Depends(require_authenticated_user),
    db: Session = Depends(get_db),
):
    uid = user.id
    email = user.email
    db.delete(user)
    db.commit()
    response.delete_cookie("access_token")
    write_audit_log(
        db,
        actor_user_id=None,
        actor_role="citizen",
        action="account_deleted",
        entity_type="user",
        entity_id=str(uid),
        details={"email": email},
        ip_address=request.client.host if request.client else None,
    )
    return {"message": "Your account and personal records have been permanently deleted."}
