from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class StaffInvite(BaseModel):
    email: EmailStr
    full_name: str
    can_manage_customers: bool = False
    can_manage_ledgers: bool = False
    can_manage_payments: bool = False
    can_view_analytics: bool = False
    can_send_reminders: bool = False
    can_export_data: bool = False


class StaffPermissionUpdate(BaseModel):
    can_manage_customers: Optional[bool] = None
    can_manage_ledgers: Optional[bool] = None
    can_manage_payments: Optional[bool] = None
    can_view_analytics: Optional[bool] = None
    can_send_reminders: Optional[bool] = None
    can_export_data: Optional[bool] = None


class StaffPermissionResponse(BaseModel):
    id: int
    staff_user_id: int
    owner_id: int
    can_manage_customers: bool
    can_manage_ledgers: bool
    can_manage_payments: bool
    can_view_analytics: bool
    can_send_reminders: bool
    can_export_data: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class StaffMemberResponse(BaseModel):
    user_id: int
    email: str
    full_name: str
    is_active: bool
    permissions: StaffPermissionResponse

    class Config:
        from_attributes = True

