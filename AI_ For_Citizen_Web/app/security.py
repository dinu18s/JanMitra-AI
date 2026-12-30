import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from collections import defaultdict, deque
from typing import Optional

import jwt
from cryptography.fernet import Fernet, InvalidToken
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import AuditLog, User

# --- Password Hashing (scrypt) ---

def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt.encode("utf-8"),
        n=16384,
        r=8,
        p=1,
        dklen=32,
    )
    return f"scrypt${salt}${base64.b64encode(derived).decode('ascii')}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algo, salt, b64_hash = stored_hash.split("$", 2)
        if algo != "scrypt":
            return False
        derived = hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt.encode("utf-8"),
            n=16384,
            r=8,
            p=1,
            dklen=32,
        )
        expected = base64.b64decode(b64_hash.encode("ascii"))
        return hmac.compare_digest(derived, expected)
    except Exception:
        return False


# --- Sensitive Field Encryption (Fernet) ---

def _get_fernet() -> Fernet:
    raw = settings.FIELD_ENCRYPTION_KEY.strip()
    if raw:
        try:
            return Fernet(raw.encode("utf-8"))
        except Exception:
            pass
    digest = hashlib.sha256(settings.SECRET_KEY.encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def encrypt_sensitive(value: Optional[str]) -> Optional[str]:
    if not value:
        return value
    return _get_fernet().encrypt(value.encode("utf-8")).decode("utf-8")


def decrypt_sensitive(token: Optional[str]) -> Optional[str]:
    if not token:
        return token
    try:
        return _get_fernet().decrypt(token.encode("utf-8")).decode("utf-8")
    except (InvalidToken, Exception):
        return None


# --- JWT Sessions ---

def create_access_token(user_id: int, role: str) -> str:
    now = int(time.time())
    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": now,
        "exp": now + settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")


def decode_access_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
    except jwt.PyJWTError:
        return None


def get_session_token(request: Request) -> str:
    state_sid = getattr(request.state, "guest_session", None)
    cookie_sid = request.cookies.get("guest_session")
    header_sid = request.headers.get("X-Session-Token")
    return header_sid or cookie_sid or state_sid or "guest-default"


def get_current_user(request: Request, db: Session = Depends(get_db)) -> Optional[User]:
    token = None
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:].strip()
    if not token:
        token = request.cookies.get("access_token")
    if not token:
        return None
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        return None
    user = db.query(User).filter(User.id == int(payload["sub"]), User.is_active.is_(True)).first()
    return user


def require_authenticated_user(user: Optional[User] = Depends(get_current_user)) -> User:
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please log in or continue in Guest Mode for public features.",
        )
    return user


def require_admin(request: Request, user: Optional[User] = Depends(get_current_user), db: Session = Depends(get_db)) -> User:
    if not user:
        write_audit_log(
            db,
            actor_user_id=None,
            actor_role="anonymous",
            action="unauthorized_admin_access",
            entity_type="admin_panel",
            entity_id=None,
            details={"path": str(request.url.path)},
            ip_address=request.client.host if request.client else None,
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Administrator authentication required.",
        )
    if user.role != "admin" or not user.admin_profile:
        write_audit_log(
            db,
            actor_user_id=user.id,
            actor_role=user.role,
            action="forbidden_admin_access",
            entity_type="admin_panel",
            entity_id=str(user.id),
            details={"path": str(request.url.path)},
            ip_address=request.client.host if request.client else None,
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Administrator privileges required.",
        )
    return user


# --- Rate Limiting ---

_rate_buckets: dict[str, deque[float]] = defaultdict(deque)


def check_rate_limit(request: Request, bucket: str = "api", limit: Optional[int] = None):
    max_req = limit or settings.RATE_LIMIT_PER_MIN
    client_ip = request.client.host if request.client else "unknown"
    key = f"{bucket}:{client_ip}"
    now = time.time()
    window = _rate_buckets[key]
    while window and now - window[0] > 60:
        window.popleft()
    if len(window) >= max_req:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests. Please wait a moment and try again.",
        )
    window.append(now)


# --- Audit Logging ---

def write_audit_log(
    db: Session,
    *,
    actor_user_id: Optional[int],
    actor_role: str,
    action: str,
    entity_type: str,
    entity_id: Optional[str],
    details: dict,
    ip_address: Optional[str] = None,
):
    entry = AuditLog(
        actor_user_id=actor_user_id,
        actor_role=actor_role,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details_json=json.dumps(details, ensure_ascii=False),
        ip_address=ip_address,
    )
    db.add(entry)
    db.commit()


def sanitize_filename(filename: str) -> str:
    base = os.path.basename(filename or "document.txt")
    safe = "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in base)
    return safe[:120] or "document.txt"
