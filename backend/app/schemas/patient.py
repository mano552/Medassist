from pydantic import BaseModel
from typing import Optional
from datetime import date


class PatientCreate(BaseModel):
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    blood_group: Optional[str] = None
    address: Optional[str] = None
    emergency_contact: Optional[str] = None
    allergies: Optional[str] = None
    medical_history: Optional[str] = None
    age: Optional[int] = None
    bp_level: Optional[str] = None
    cholesterol: Optional[str] = None
    na_to_k_ratio: Optional[str] = None


class PatientOut(BaseModel):
    id: int
    user_id: int
    gender: Optional[str] = None
    blood_group: Optional[str] = None
    age: Optional[int] = None
    allergies: Optional[str] = None
    medical_history: Optional[str] = None
    bp_level: Optional[str] = None
    cholesterol: Optional[str] = None

    class Config:
        from_attributes = True
