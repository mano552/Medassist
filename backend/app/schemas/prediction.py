from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class PredictionCreate(BaseModel):
    symptoms: List[str]
    patient_id: Optional[int] = None


class FeedbackCreate(BaseModel):
    prediction_id: int
    feedback_type: str          # correct / incorrect / partial
    actual_disease: Optional[str] = None
    notes: Optional[str] = None


class PredictionOut(BaseModel):
    id: int
    predicted_disease: str
    confidence: float
    risk_level: str
    risk_score: int
    recommended_department: str
    input_symptoms: str
    created_at: datetime

    class Config:
        from_attributes = True
