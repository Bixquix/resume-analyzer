from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime

# ------------------ USER MODEL ------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(200), nullable=False)

    # One-to-many: user → resumes
    resumes = relationship("Resume", back_populates="owner", cascade="all, delete-orphan")


# ------------------ RESUME MODEL ------------------
class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(200), nullable=False)    # Original file name
    filepath = Column(String(300), nullable=False)    # Local file path
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    uploaded_at = Column(DateTime, default=datetime.utcnow)  # Upload timestamp
    
    # Relationship back to User
    owner = relationship("User", back_populates="resumes")
