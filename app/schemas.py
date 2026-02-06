from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List

# ---------------- USER SCHEMAS ----------------

# Schema for creating a new user (registration)
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str


# Schema for returning user info (without password)
class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr

    class Config:
        orm_mode = True  # Works with SQLAlchemy models


# ⚠️ NOTE: Login schema not needed anymore because we use OAuth2PasswordRequestForm
# Keeping it here only if you want JSON-based login later.
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# Token response schema
class Token(BaseModel):
    access_token: str
    token_type: str


# ---------------- RESUME SCHEMAS ----------------

# Schema for returning a single resume
class ResumeResponse(BaseModel):
    id: int
    filename: str
    filepath: str
    uploaded_at: Optional[datetime] = None
    user_id: int

    class Config:
        orm_mode = True


# Schema for listing multiple resumes (if you want to embed under user)
class UserWithResumes(UserResponse):
    resumes: List[ResumeResponse] = []
