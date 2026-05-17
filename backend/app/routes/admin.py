from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..security.auth import get_current_user, require_roles
from ..models.user import User, Role
from ..models.patient import Patient
from ..models.prediction import Prediction
from ..models.prescription import Prescription
from ..models.feedback import DoctorFeedback
from ..security.audit import AuditLog

router = APIRouter(tags=["Admin"])


def require_admin(current_user: User = Depends(require_roles(Role.ADMIN))):
    return current_user


@router.get("/dashboard")
def admin_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    total_users = db.query(User).count()
    total_doctors = db.query(User).filter(User.role == Role.DOCTOR).count()
    total_patients = db.query(User).filter(User.role == Role.PATIENT).count()
    total_pharmacists = db.query(User).filter(User.role == Role.PHARMACIST).count()
    total_predictions = db.query(Prediction).count()
    total_prescriptions = db.query(Prescription).count()

    # Feedback stats
    correct_fb = db.query(DoctorFeedback).filter(DoctorFeedback.feedback_type == "correct").count()
    incorrect_fb = db.query(DoctorFeedback).filter(DoctorFeedback.feedback_type == "incorrect").count()
    total_fb = correct_fb + incorrect_fb
    accuracy = round((correct_fb / total_fb * 100), 2) if total_fb > 0 else 0

    # Risk distribution
    emergency = db.query(Prediction).filter(Prediction.risk_level == "Emergency").count()
    high = db.query(Prediction).filter(Prediction.risk_level == "High").count()
    medium = db.query(Prediction).filter(Prediction.risk_level == "Medium").count()
    low = db.query(Prediction).filter(Prediction.risk_level == "Low").count()

    return {
        "stats": {
            "total_users": total_users,
            "total_doctors": total_doctors,
            "total_patients": total_patients,
            "total_pharmacists": total_pharmacists,
            "total_predictions": total_predictions,
            "total_prescriptions": total_prescriptions
        },
        "ai_performance": {
            "total_feedback": total_fb,
            "correct_predictions": correct_fb,
            "incorrect_predictions": incorrect_fb,
            "model_accuracy": accuracy
        },
        "risk_distribution": {
            "emergency": emergency,
            "high": high,
            "medium": medium,
            "low": low
        }
    }


@router.get("/users")
def get_all_users(
    role: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    query = db.query(User)
    if role:
        try:
            role_enum = Role(role)
            query = query.filter(User.role == role_enum)
        except ValueError:
            pass  # invalid role string — return all
    users = query.all()
    return [
        {
            "id": u.id,
            "full_name": u.full_name,
            "email": u.email,
            "role": u.role.value,
            "is_active": u.is_active,
            "is_approved": getattr(u, "is_approved", True),
            "approved_at": str(getattr(u, "approved_at", None)) if getattr(u, "approved_at", None) else None,
            "approved_by": getattr(u, "approved_by", None),
            "phone": u.phone,
            "specialization": u.specialization,
            "department": u.department,
            "created_at": str(u.created_at)
        }
        for u in users
    ]


@router.get("/pending-approvals")
def pending_approvals(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    pending = db.query(User).filter(
        User.role.in_([Role.DOCTOR, Role.PHARMACIST]),
        User.is_active == True,
        User.is_approved == False
    ).order_by(User.created_at.desc()).all()
    return [
        {
            "id": u.id,
            "full_name": u.full_name,
            "email": u.email,
            "role": u.role.value,
            "specialization": u.specialization,
            "department": u.department,
            "created_at": str(u.created_at),
        }
        for u in pending
    ]


@router.put("/users/{user_id}/approve")
def approve_user(
    user_id: int,
    approve: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    from sqlalchemy.sql import func

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.role not in [Role.DOCTOR, Role.PHARMACIST]:
        raise HTTPException(status_code=400, detail="Only doctor/pharmacist require approval")

    user.is_approved = bool(approve)
    user.approved_at = func.now() if approve else None
    user.approved_by = current_user.id if approve else None
    db.commit()
    return {"message": "User approval updated", "user_id": user.id, "is_approved": user.is_approved}


@router.put("/users/{user_id}/toggle")
def toggle_user_status(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    # Prevent deactivating yourself or any admin account
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="You cannot deactivate your own account")
    if user.role == Role.ADMIN:
        raise HTTPException(status_code=400, detail="Admin accounts cannot be deactivated")
    user.is_active = not user.is_active
    db.commit()
    status = "activated" if user.is_active else "deactivated"
    return {"message": f"User {status} successfully"}


@router.get("/predictions")
def get_all_predictions(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    predictions = db.query(Prediction).order_by(Prediction.created_at.desc()).limit(100).all()
    return [
        {
            "id": p.id,
            "predicted_disease": p.predicted_disease,
            "confidence": p.confidence,
            "risk_level": p.risk_level,
            "input_symptoms": p.input_symptoms,
            "doctor_feedback": p.doctor_feedback,
            "created_at": str(p.created_at)
        }
        for p in predictions
    ]


@router.get("/audit-logs")
def get_audit_logs(
    limit: int = 200,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()
    return [
        {
            "id": l.id,
            "action": l.action,
            "user_id": l.user_id,
            "user_email": l.user_email,
            "user_role": l.user_role,
            "resource": l.resource,
            "ip_address": l.ip_address,
            "status": l.status,
            "details": l.details,
            "created_at": str(l.created_at)
        }
        for l in logs
    ]
