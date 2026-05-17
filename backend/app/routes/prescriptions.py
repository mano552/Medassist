from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import json
from ..database import get_db
from ..security.auth import get_current_user
from ..models.user import User, Role
from ..models.prescription import Prescription
from ..models.patient import Patient
from ..schemas.prescription import PrescriptionCreate

router = APIRouter(tags=["Prescriptions"])


@router.post("/")
def create_prescription(
    data: PrescriptionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != Role.DOCTOR:
        raise HTTPException(status_code=403, detail="Only doctors can create prescriptions")

    patient = db.query(Patient).filter(Patient.id == data.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    prescription = Prescription(
        patient_id=data.patient_id,
        doctor_id=current_user.id,
        prediction_id=data.prediction_id,
        diagnosis=data.diagnosis,
        medicines=json.dumps([m.model_dump() for m in data.medicines]),
        instructions=data.instructions,
        follow_up_date=data.follow_up_date,
        status="active"
    )
    db.add(prescription)
    db.commit()
    db.refresh(prescription)

    return {
        "message": "Prescription created successfully",
        "prescription_id": prescription.id
    }


@router.get("/patient/{patient_id}")
def get_patient_prescriptions(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    prescriptions = db.query(Prescription).filter(
        Prescription.patient_id == patient_id
    ).order_by(Prescription.created_at.desc()).all()

    result = []
    for p in prescriptions:
        result.append({
            "id": p.id,
            "diagnosis": p.diagnosis,
            "medicines": json.loads(p.medicines) if p.medicines else [],
            "instructions": p.instructions,
            "follow_up_date": p.follow_up_date,
            "status": p.status,
            "doctor_name": p.doctor.full_name if p.doctor else "Unknown",
            "created_at": str(p.created_at)
        })
    return {"prescriptions": result, "total": len(result)}


@router.get("/my")
def get_my_prescriptions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != Role.PATIENT:
        raise HTTPException(status_code=403, detail="Only patients can access this")

    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    prescriptions = db.query(Prescription).filter(
        Prescription.patient_id == patient.id
    ).order_by(Prescription.created_at.desc()).all()

    result = []
    for p in prescriptions:
        result.append({
            "id": p.id,
            "diagnosis": p.diagnosis,
            "medicines": json.loads(p.medicines) if p.medicines else [],
            "instructions": p.instructions,
            "follow_up_date": p.follow_up_date,
            "status": p.status,
            "doctor_name": p.doctor.full_name if p.doctor else "Unknown",
            "created_at": str(p.created_at)
        })
    return {"prescriptions": result, "total": len(result)}


@router.put("/{prescription_id}/dispense")
def dispense_prescription(
    prescription_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in [Role.PHARMACIST, Role.DOCTOR, Role.ADMIN]:
        raise HTTPException(status_code=403, detail="Not authorized")

    prescription = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    if not prescription:
        raise HTTPException(status_code=404, detail="Prescription not found")

    prescription.status = "dispensed"
    db.commit()
    return {"message": "Prescription marked as dispensed"}
