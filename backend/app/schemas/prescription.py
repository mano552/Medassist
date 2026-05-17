from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class MedicineItem(BaseModel):
    name: str
    dosage: str
    frequency: str
    days: str
    instructions: Optional[str] = None


class PrescriptionCreate(BaseModel):
    patient_id: int
    prediction_id: Optional[int] = None
    diagnosis: str
    medicines: List[MedicineItem]
    instructions: Optional[str] = None
    follow_up_date: Optional[str] = None


class PrescriptionOut(BaseModel):
    id: int
    patient_id: int
    doctor_id: int
    diagnosis: str
    medicines: str
    instructions: Optional[str] = None
    follow_up_date: Optional[str] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
