"""
Audit Logging — records every sensitive action to the audit_logs table.
Covers: login, logout, register, predict, prescribe, view_patient, etc.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from ..database import Base, SessionLocal


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    user_email = Column(String(100), nullable=True)
    user_role = Column(String(20), nullable=True)
    action = Column(String(100), nullable=False)       # e.g. LOGIN, PREDICT, CREATE_PRESCRIPTION
    resource = Column(String(100), nullable=True)      # e.g. patient/5, prediction/12
    ip_address = Column(String(50), nullable=True)
    status = Column(String(20), default="success")     # success / failure
    details = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


def log_action(
    action: str,
    user_id: int = None,
    user_email: str = None,
    user_role: str = None,
    resource: str = None,
    ip_address: str = None,
    status: str = "success",
    details: str = None
):
    """Write an audit log entry. Fire-and-forget — never raises."""
    try:
        db = SessionLocal()
        entry = AuditLog(
            user_id=user_id,
            user_email=user_email,
            user_role=user_role,
            action=action,
            resource=resource,
            ip_address=ip_address,
            status=status,
            details=details
        )
        db.add(entry)
        db.commit()
        db.close()
    except Exception:
        pass  # Audit must never break the main flow
