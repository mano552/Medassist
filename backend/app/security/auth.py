"""
Authentication & Authorization
- SHA-256 password hashing
- JWT access tokens (HS256)
- RBAC via Role enum
- get_current_user dependency
- require_roles() factory for route-level authorization
"""
import hashlib
from datetime import datetime, timedelta
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from ..models.user import User, Role
from ..config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


# ─── Password Hashing (SHA-256) ───────────────────────────────
def get_password_hash(password: str) -> str:
    """SHA-256 hash of password."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(plain: str, hashed: str) -> bool:
    return get_password_hash(plain) == hashed


# ─── JWT ──────────────────────────────────────────────────────
def create_access_token(data: dict) -> str:
    payload = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload["exp"] = expire
    payload["iat"] = datetime.utcnow()
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is invalid or expired",
            headers={"WWW-Authenticate": "Bearer"},
        )


# ─── DB Auth ──────────────────────────────────────────────────
def authenticate_user(db: Session, email: str, password: str):
    # Parameterized query via SQLAlchemy ORM — SQL injection safe
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.password_hash):
        return None
    return user


# ─── Current User Dependency ──────────────────────────────────
def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    from ..database import SessionLocal
    payload = decode_token(token)
    email: str = payload.get("sub")
    if not email:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        if not user.is_active:
            raise HTTPException(status_code=403, detail="Account is deactivated")
        return user
    finally:
        db.close()


# ─── RBAC Factory ─────────────────────────────────────────────
def require_roles(*roles: Role):
    """
    Usage:  Depends(require_roles(Role.DOCTOR, Role.ADMIN))
    Returns the current user if their role is in the allowed list.
    """
    def _check(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {[r.value for r in roles]}"
            )
        # Staff approval enforcement (patients/admin unaffected)
        if current_user.role in [Role.DOCTOR, Role.PHARMACIST] and not getattr(current_user, "is_approved", False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account pending admin approval"
            )
        return current_user
    return _check
