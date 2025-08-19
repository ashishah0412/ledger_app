from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal
from ..models.payment import PaymentStatus


class PaymentBase(BaseModel):
    customer_id: int
    amount: Decimal
    due_date: Optional[datetime] = None
    notes: Optional[str] = None
    reference_number: Optional[str] = None


class PaymentCreate(PaymentBase):
    pass


class PaymentUpdate(BaseModel):
    amount: Optional[Decimal] = None
    paid_amount: Optional[Decimal] = None
    status: Optional[PaymentStatus] = None
    due_date: Optional[datetime] = None
    payment_date: Optional[datetime] = None
    notes: Optional[str] = None
    reference_number: Optional[str] = None


class PaymentInDB(PaymentBase):
    id: int
    paid_amount: Decimal
    status: PaymentStatus
    payment_date: Optional[datetime] = None
    created_by: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PaymentResponse(PaymentInDB):
    customer_name: Optional[str] = None
    created_by_name: Optional[str] = None
    remaining_amount: Optional[Decimal] = None

