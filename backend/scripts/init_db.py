import sys
import os

# Add backend folder to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models.user import User, Role
from sqlalchemy.orm import Session
import hashlib

def get_password_hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    print("🗄️ Creating SQLite Database Tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created successfully!")

    db: Session = SessionLocal()
    
    try:
        admin = db.query(User).filter(User.email == "admin@medassist.com").first()
        
        if not admin:
            admin_user = User(
                full_name="System Admin",
                email="admin@medassist.com",
                password_hash=get_password_hash("admin123"),
                role=Role.ADMIN,
                is_active=True
            )
            
            db.add(admin_user)
            db.commit()
            
            print("👑 Default Admin Created Successfully!")
            print("   Email    : admin@medassist.com")
            print("   Password  : admin123")
            print("   Role      : ADMIN")
        else:
            print("✅ Admin user already exists.")
            
    except Exception as e:
        print(f"❌ Error creating admin: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()