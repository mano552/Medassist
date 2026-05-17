"""
Auth Routes
- POST /register  — public signup (patient/doctor/pharmacist)
- POST /login     — returns JWT + role
- GET  /me        — current user info
- GET  /users     — admin/doctor list users

Security applied:
  Rate limiting   → login: 5/min, register: 3/min
  Audit logging   → every login attempt (success + failure)
  RBAC            → /users restricted to admin/doctor
  SQL injection   → SQLAlchemy ORM parameterized queries only
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas.user import UserCreate, UserLogin, Token, UserOut
from ..security.auth import authenticate_user, create_access_token, get_password_hash, get_current_user, require_roles
from ..security.rate_limit import check_rate_limit, get_client_ip
from ..security.audit import log_action
from ..models.user import User, Role
from ..models.patient import Patient

router = APIRouter(tags=["Authentication"])


# ─── REGISTER ────────────────────────────────────────────────
@router.post("/register", response_model=dict, status_code=201)
def register(user: UserCreate, request: Request, db: Session = Depends(get_db)):
    ip = get_client_ip(request)
    check_rate_limit(f"register:{ip}", max_requests=3, window_seconds=60, action="registration")

    # Check duplicate email — parameterized via ORM (SQL injection safe)
    if db.query(User).filter(User.email == user.email).first():
        log_action("REGISTER_FAIL", user_email=user.email, ip_address=ip,
                   status="failure", details="Email already registered")
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = User(
        full_name=user.full_name,
        email=user.email,
        password_hash=get_password_hash(user.password),   # SHA-256
        role=user.role,
        phone=user.phone,
        specialization=user.specialization,
        department=user.department,
        is_active=True,
        is_approved=(user.role == Role.PATIENT)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Auto-create patient profile
    if user.role == Role.PATIENT:
        db.add(Patient(user_id=new_user.id))
        db.commit()

    log_action("REGISTER", user_id=new_user.id, user_email=new_user.email,
               user_role=new_user.role.value, ip_address=ip,
               details=f"New {new_user.role.value} registered")

    return {"message": "Account created successfully", "role": new_user.role.value}


# ─── LOGIN ───────────────────────────────────────────────────
@router.post("/login", response_model=Token)
def login(credentials: UserLogin, request: Request, db: Session = Depends(get_db)):
    ip = get_client_ip(request)
    check_rate_limit(f"login:{ip}", max_requests=5, window_seconds=60, action="login")

    user = authenticate_user(db, credentials.email, credentials.password)

    if not user:
        log_action("LOGIN_FAIL", user_email=credentials.email, ip_address=ip,
                   status="failure", details="Invalid credentials")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Approval gate for staff accounts
    if user.role in [Role.DOCTOR, Role.PHARMACIST] and not getattr(user, "is_approved", False):
        log_action("LOGIN_FAIL", user_id=user.id, user_email=user.email, user_role=user.role.value,
                   ip_address=ip, status="failure", details="Account pending admin approval")
        raise HTTPException(status_code=403, detail="Account pending admin approval")

    token = create_access_token({
        "sub": user.email,
        "role": user.role.value,
        "user_id": user.id
    })

    log_action("LOGIN", user_id=user.id, user_email=user.email,
               user_role=user.role.value, ip_address=ip)

    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role.value,
        "full_name": user.full_name,
        "user_id": user.id,
        "is_approved": getattr(user, "is_approved", False)
    }


# ─── ME ──────────────────────────────────────────────────────
@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


# ─── LIST USERS (admin / doctor only) ────────────────────────
@router.get("/users", response_model=list[UserOut])
def list_users(
    role: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.ADMIN, Role.DOCTOR))
):
    query = db.query(User)
    if role:
        query = query.filter(User.role == role)
    return query.all()
