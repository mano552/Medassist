from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..security.auth import get_current_user, require_roles
from ..security.encryption import encrypt_field, decrypt_field
from ..security.audit import log_action
from ..models.user import User, Role
from ..models.patient import Patient
from ..schemas.patient import PatientCreate, PatientOut

router = APIRouter(tags=["Patients"])


@router.get("/", response_model=list[dict])
def get_all_patients(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.ADMIN, Role.DOCTOR, Role.PHARMACIST))
):
    patients = db.query(Patient).join(User).filter(User.is_active == True).all()
    result = []
    for p in patients:
        result.append({
            "id": p.id,
            "user_id": p.user_id,
            "full_name": p.user.full_name,
            "email": p.user.email,
            "phone": p.user.phone,
            "gender": p.gender,
            "blood_group": p.blood_group,
            "age": p.age,
            "allergies": decrypt_field(p.allergies) if p.allergies else None,
            "medical_history": decrypt_field(p.medical_history) if p.medical_history else None,
            "bp_level": p.bp_level,
            "cholesterol": p.cholesterol
        })
    return result


@router.get("/me")
def get_my_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != Role.PATIENT:
        raise HTTPException(status_code=403, detail="Only patients can access this")

    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    log_action("VIEW_PROFILE", user_id=current_user.id, user_email=current_user.email,
               user_role=current_user.role.value, resource=f"patient/{patient.id}")

    return {
        "id": patient.id,
        "user_id": patient.user_id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "phone": current_user.phone,
        "gender": patient.gender,
        "blood_group": patient.blood_group,
        "age": patient.age,
        "allergies": decrypt_field(patient.allergies) if patient.allergies else None,
        "medical_history": decrypt_field(patient.medical_history) if patient.medical_history else None,
        "bp_level": patient.bp_level,
        "cholesterol": patient.cholesterol,
        "na_to_k_ratio": patient.na_to_k_ratio
    }


@router.put("/me")
def update_my_profile(
    data: PatientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != Role.PATIENT:
        raise HTTPException(status_code=403, detail="Only patients can update their profile")

    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        patient = Patient(user_id=current_user.id)
        db.add(patient)

    update_data = data.model_dump(exclude_unset=True)

    # AES-256 encrypt sensitive PHI fields before storing
    for sensitive_field in ['medical_history', 'allergies', 'address']:
        if sensitive_field in update_data and update_data[sensitive_field]:
            update_data[sensitive_field] = encrypt_field(update_data[sensitive_field])

    for field, value in update_data.items():
        setattr(patient, field, value)

    db.commit()
    db.refresh(patient)

    log_action("UPDATE_PROFILE", user_id=current_user.id, user_email=current_user.email,
               user_role=current_user.role.value, resource=f"patient/{patient.id}")

    return {"message": "Profile updated successfully"}


@router.get("/{patient_id}")
def get_patient_by_id(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.ADMIN, Role.DOCTOR, Role.PHARMACIST))
):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    log_action("VIEW_PATIENT", user_id=current_user.id, user_email=current_user.email,
               user_role=current_user.role.value, resource=f"patient/{patient_id}")

    return {
        "id": patient.id,
        "user_id": patient.user_id,
        "full_name": patient.user.full_name,
        "email": patient.user.email,
        "phone": patient.user.phone,
        "gender": patient.gender,
        "blood_group": patient.blood_group,
        "age": patient.age,
        "allergies": decrypt_field(patient.allergies) if patient.allergies else None,
        "medical_history": decrypt_field(patient.medical_history) if patient.medical_history else None,
        "bp_level": patient.bp_level,
        "cholesterol": patient.cholesterol
    }
