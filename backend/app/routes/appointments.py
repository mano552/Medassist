from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..security.auth import get_current_user
from ..models.user import User, Role
from ..models.appointment import Appointment
from ..models.patient import Patient
from ..schemas.appointment import AppointmentCreate

router = APIRouter(tags=["Appointments"])


@router.post("/")
def create_appointment(
    data: AppointmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    appointment = Appointment(
        patient_id=data.patient_id,
        doctor_id=data.doctor_id,
        appointment_date=data.appointment_date,
        appointment_time=data.appointment_time,
        department=data.department,
        reason=data.reason,
        status="scheduled"
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return {"message": "Appointment scheduled", "appointment_id": appointment.id}


@router.get("/my")
def get_my_appointments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role == Role.PATIENT:
        patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
        if not patient:
            return {"appointments": []}
        appointments = db.query(Appointment).filter(
            Appointment.patient_id == patient.id
        ).order_by(Appointment.appointment_date.desc()).all()
    elif current_user.role == Role.DOCTOR:
        appointments = db.query(Appointment).filter(
            Appointment.doctor_id == current_user.id
        ).order_by(Appointment.appointment_date.desc()).all()
    else:
        appointments = db.query(Appointment).order_by(Appointment.appointment_date.desc()).all()

    result = []
    for a in appointments:
        result.append({
            "id": a.id,
            "patient_name": a.patient.user.full_name if a.patient else "Unknown",
            "doctor_name": a.doctor.full_name if a.doctor else "Unknown",
            "appointment_date": str(a.appointment_date),
            "appointment_time": a.appointment_time,
            "department": a.department,
            "reason": a.reason,
            "status": a.status,
            "created_at": str(a.created_at)
        })
    return {"appointments": result, "total": len(result)}


@router.put("/{appointment_id}/status")
def update_appointment_status(
    appointment_id: int,
    status: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    if status not in ["scheduled", "completed", "cancelled"]:
        raise HTTPException(status_code=400, detail="Invalid status")

    appointment.status = status
    db.commit()
    return {"message": f"Appointment {status}"}
