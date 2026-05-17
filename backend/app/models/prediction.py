from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text, DateTime, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..database import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    doctor_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    input_symptoms = Column(Text, nullable=False)          # comma-separated
    predicted_disease = Column(String(200), nullable=False)
    confidence = Column(Float, nullable=False)
    risk_level = Column(String(20), nullable=False)
    risk_score = Column(Integer, default=0)
    recommended_department = Column(String(100))
    recommended_medicines = Column(Text)                   # JSON string
    top_predictions = Column(Text)                         # JSON string
    doctor_feedback = Column(String(20), nullable=True)    # correct / incorrect
    doctor_notes = Column(Text, nullable=True)
    actual_disease = Column(String(200), nullable=True)    # doctor correction

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    patient = relationship("Patient", foreign_keys=[patient_id])
    doctor = relationship("User", foreign_keys=[doctor_id])
