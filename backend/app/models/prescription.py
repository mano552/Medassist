from sqlalchemy import Column, Integer, String, ForeignKey, Text, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..database import Base


class Prescription(Base):
    __tablename__ = "prescriptions"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    prediction_id = Column(Integer, ForeignKey("predictions.id"), nullable=True)
    diagnosis = Column(String(200))
    medicines = Column(Text, nullable=False)    # JSON: [{name, dosage, frequency, days}]
    instructions = Column(Text)
    follow_up_date = Column(String(20), nullable=True)
    status = Column(String(20), default="active")   # active / dispensed / expired
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    patient = relationship("Patient", foreign_keys=[patient_id])
    doctor = relationship("User", foreign_keys=[doctor_id])
    prediction = relationship("Prediction", foreign_keys=[prediction_id])
