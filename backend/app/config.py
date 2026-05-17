from pydantic_settings import BaseSettings
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./medassist.db"
    SECRET_KEY: str = "medassist-super-secret-key-2025-change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    DEBUG: bool = True

    # Extra fields allowed karne ke liye
    class Config:
        env_file = ".env"
        extra = "ignore"          # ← Yeh line important hai
        arbitrary_types_allowed = True

settings = Settings()