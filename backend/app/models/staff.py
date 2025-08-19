from sqlalchemy import Column, Integer, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..db.database import Base


class StaffPermission(Base):
    __tablename__ = "staff_permissions"

    id = Column(Integer, primary_key=True, index=True)
    staff_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    can_manage_customers = Column(Boolean, default=False)
    can_manage_ledgers = Column(Boolean, default=False)
    can_manage_payments = Column(Boolean, default=False)
    can_view_analytics = Column(Boolean, default=False)
    can_send_reminders = Column(Boolean, default=False)
    can_export_data = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    staff_user = relationship("User", foreign_keys=[staff_user_id], back_populates="staff_permissions")
    owner = relationship("User", foreign_keys=[owner_id])

