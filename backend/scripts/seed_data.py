"""Seed sample doctors, patients, and pharmacist for demo."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models.user import User, Role
from app.models.patient import Patient
import hashlib

def hash_pw(p): return hashlib.sha256(p.encode()).hexdigest()

db = SessionLocal()

users = [
    {"full_name": "Dr. Ahmed Khan", "email": "doctor@medassist.com", "password": "doctor123",
     "role": Role.DOCTOR, "phone": "0300-1234567", "specialization": "General Medicine", "department": "General Medicine"},
    {"full_name": "Dr. Sara Ali", "email": "doctor2@medassist.com", "password": "doctor123",
     "role": Role.DOCTOR, "phone": "0301-2345678", "specialization": "Cardiology", "department": "Cardiology"},
    {"full_name": "Ali Hassan", "email": "patient@medassist.com", "password": "patient123",
     "role": Role.PATIENT, "phone": "0302-3456789"},
    {"full_name": "Fatima Malik", "email": "patient2@medassist.com", "password": "patient123",
     "role": Role.PATIENT, "phone": "0303-4567890"},
    {"full_name": "Pharmacist Usman", "email": "pharma@medassist.com", "password": "pharma123",
     "role": Role.PHARMACIST, "phone": "0304-5678901"},
]

for u in users:
    existing = db.query(User).filter(User.email == u["email"]).first()
    if not existing:
        user = User(
            full_name=u["full_name"], email=u["email"],
            password_hash=hash_pw(u["password"]), role=u["role"],
            phone=u.get("phone"), specialization=u.get("specialization"),
            department=u.get("department"), is_active=True
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        if u["role"] == Role.PATIENT:
            patient = Patient(
                user_id=user.id, gender="Male" if "Ali" in u["full_name"] else "Female",
                blood_group="B+", age=30, bp_level="NORMAL", cholesterol="NORMAL",
                allergies="None", medical_history="No significant history"
            )
            db.add(patient)
            db.commit()
        print(f"✅ Created: {u['email']} ({u['role'].value})")
    else:
        print(f"⏭️  Exists: {u['email']}")

db.close()
print("\n🎉 Seed data complete!")
print("\nLogin credentials:")
print("  Admin:      admin@medassist.com   / admin123")
print("  Doctor:     doctor@medassist.com  / doctor123")
print("  Patient:    patient@medassist.com / patient123")
print("  Pharmacist: pharma@medassist.com  / pharma123")
