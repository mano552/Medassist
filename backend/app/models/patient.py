from sqlalchemy import Column, Integer, String, ForeignKey, Text, Date
from sqlalchemy.orm import relationship
from ..database import Base


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)

    date_of_birth = Column(Date, nullable=True)
    gender = Column(String(20))
    blood_group = Column(String(10))
    address = Column(Text)
    emergency_contact = Column(String(100))
    allergies = Column(Text)
    medical_history = Column(Text)
    age = Column(Integer, nullable=True)
    bp_level = Column(String(20), nullable=True)        # LOW / NORMAL / HIGH
    cholesterol = Column(String(20), nullable=True)     # NORMAL / HIGH
    na_to_k_ratio = Column(String(20), nullable=True)   # sodium-potassium ratio

    user = relationship("User", back_populates="patient", uselist=False)
    prescriptions = relationship("Prescription", foreign_keys="Prescription.patient_id", back_populates="patient")
    predictions = relationship("Prediction", foreign_keys="Prediction.patient_id", back_populates="patient")
    appointments = relationship("Appointment", foreign_keys="Appointment.patient_id", back_populates="patient")
