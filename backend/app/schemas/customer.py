from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from decimal import Decimal


class CustomerBase(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    relationship_type: Optional[str] = None
    notes: Optional[str] = None


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    relationship_type: Optional[str] = None
    notes: Optional[str] = None


class CustomerInDB(CustomerBase):
    id: int
    balance: Decimal
    owner_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CustomerResponse(CustomerInDB):
    pass


class CustomerWithBalance(CustomerResponse):
    outstanding_amount: Optional[Decimal] = None
    overdue_amount: Optional[Decimal] = None

