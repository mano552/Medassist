from pydantic import BaseModel, EmailStr
from typing import Optional
from ..models.user import Role


class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    role: Role
    phone: Optional[str] = None
    specialization: Optional[str] = None
    department: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


from datetime import datetime

class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    phone: Optional[str] = None
    specialization: Optional[str] = None
    department: Optional[str] = None
    is_active: bool
    is_approved: bool
    approved_at: Optional[datetime] = None
    approved_by: Optional[int] = None

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    full_name: str
    user_id: int
    is_approved: bool


class TokenData(BaseModel):
    email: Optional[str] = None
    role: Optional[str] = None
