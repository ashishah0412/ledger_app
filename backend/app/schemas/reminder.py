from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from ..models.reminder import ReminderType, ReminderStatus


class ReminderBase(BaseModel):
    customer_id: int
    reminder_type: ReminderType
    message: str
    scheduled_date: datetime
    is_recurring: bool = False
    recurring_interval_days: Optional[int] = None


class ReminderCreate(ReminderBase):
    pass


class ReminderUpdate(BaseModel):
    reminder_type: Optional[ReminderType] = None
    message: Optional[str] = None
    scheduled_date: Optional[datetime] = None
    is_recurring: Optional[bool] = None
    recurring_interval_days: Optional[int] = None
    status: Optional[ReminderStatus] = None


class ReminderInDB(ReminderBase):
    id: int
    sent_date: Optional[datetime] = None
    status: ReminderStatus
    created_by: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ReminderResponse(ReminderInDB):
    customer_name: Optional[str] = None
    created_by_name: Optional[str] = None

