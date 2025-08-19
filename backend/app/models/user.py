from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..db.database import Base
import enum


class UserRole(str, enum.Enum):
    OWNER = "owner"
    STAFF = "staff"
    ADMIN = "admin"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    phone = Column(String(20), unique=True, index=True, nullable=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.OWNER)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    business_name = Column(String(255), nullable=True)
    business_address = Column(Text, nullable=True)
    business_phone = Column(String(20), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    customers = relationship("Customer", back_populates="owner")
    staff_permissions = relationship("StaffPermission", back_populates="staff_user")
    activity_logs = relationship("ActivityLog", back_populates="user")

