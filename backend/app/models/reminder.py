from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..db.database import Base
import enum


class ReminderType(str, enum.Enum):
    EMAIL = "email"
    SMS = "sms"
    BOTH = "both"


class ReminderStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    SENT = "sent"
    FAILED = "failed"


class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    reminder_type = Column(Enum(ReminderType), nullable=False)
    message = Column(Text, nullable=False)
    scheduled_date = Column(DateTime(timezone=True), nullable=False)
    sent_date = Column(DateTime(timezone=True), nullable=True)
    status = Column(Enum(ReminderStatus), default=ReminderStatus.SCHEDULED)
    is_recurring = Column(Boolean, default=False)
    recurring_interval_days = Column(Integer, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    customer = relationship("Customer", back_populates="reminders")
    created_by_user = relationship("User")

