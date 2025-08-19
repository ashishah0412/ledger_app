from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..db.database import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    address = Column(Text, nullable=True)
    relationship_type = Column(String(100), nullable=True)  # supplier, customer, etc.
    notes = Column(Text, nullable=True)
    balance = Column(Numeric(15, 2), default=0.00)  # Current balance
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    owner = relationship("User", back_populates="customers")
    ledger_entries = relationship("LedgerEntry", back_populates="customer")
    payments = relationship("Payment", back_populates="customer")
    reminders = relationship("Reminder", back_populates="customer")

