"""
MedAssist AI Hospital System v2.0
Security layers implemented (Defense-in-Depth):
  1. JWT Authentication         — every protected route
  2. RBAC Authorization         — require_roles() per route
  3. SHA-256 Password Hashing   — security/auth.py
  4. AES-256 PHI Encryption     — security/encryption.py
  5. Rate Limiting              — security/rate_limit.py
  6. Audit Logging              — security/audit.py
  7. SQL Injection Prevention   — SQLAlchemy ORM (parameterized)
  8. Security Headers           — middleware below
  9. CORS                       — restricted origins
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from .database import engine
from .models import Base
from .routes.auth import router as auth_router
from .routes.ai import router as ai_router
from .routes.patients import router as patients_router
from .routes.prescriptions import router as prescriptions_router
from .routes.appointments import router as appointments_router
from .routes.admin import router as admin_router
from .routes.messages import router as messages_router
from .routes.analytics import router as analytics_router
from .chat.routes import rest_router as chat_rest_router, ws_router as chat_ws_router


# ── Security Headers Middleware (Defense-in-Depth) ────────────
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Cache-Control"] = "no-store"
        return response


app = FastAPI(
    title="MedAssist AI Hospital System",
    description="AI-powered secure hospital decision support system",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Security headers
app.add_middleware(SecurityHeadersMiddleware)

# CORS — in production restrict allow_origins to your frontend domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.on_event("startup")
def startup():
    # SQLite schema helper (non-destructive) for existing DBs
    try:
        import os
        import sqlite3
        from .config import settings

        if settings.DATABASE_URL.startswith("sqlite"):
            # resolve ./medassist.db relative to backend/ as used in .env
            db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "medassist.db")
            if os.path.exists(db_path):
                conn = sqlite3.connect(db_path)
                try:
                    cur = conn.execute("PRAGMA table_info(users)")
                    cols = {row[1] for row in cur.fetchall()}
                    if "is_approved" not in cols:
                        conn.execute("ALTER TABLE users ADD COLUMN is_approved BOOLEAN DEFAULT 0")
                    if "approved_at" not in cols:
                        conn.execute("ALTER TABLE users ADD COLUMN approved_at DATETIME NULL")
                    if "approved_by" not in cols:
                        conn.execute("ALTER TABLE users ADD COLUMN approved_by INTEGER NULL")
                    conn.commit()
                finally:
                    conn.close()
    except Exception:
        pass
    Base.metadata.create_all(bind=engine)
    print("✅ MedAssist v2.0 Started")
    print("🔐 Security: JWT + RBAC + AES-256 + SHA-256 + Rate Limiting + Audit Logs")
    print("🧠 AI Engine: Disease Prediction + Drug Recommendation + Medicine Lookup")


app.include_router(auth_router,          prefix="/api/auth")
app.include_router(ai_router,            prefix="/api/ai")
app.include_router(patients_router,      prefix="/api/patients")
app.include_router(prescriptions_router, prefix="/api/prescriptions")
app.include_router(appointments_router,  prefix="/api/appointments")
app.include_router(admin_router,         prefix="/api/admin")
app.include_router(messages_router,      prefix="/api/messages")
app.include_router(analytics_router,     prefix="/api/analytics")
app.include_router(chat_rest_router)
app.include_router(chat_ws_router)


@app.get("/")
def root():
    return {"message": "MedAssist AI Hospital System v2.0 ✅", "docs": "/docs"}
