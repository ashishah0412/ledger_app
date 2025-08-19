from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal
from ..models.ledger import TransactionType


class LedgerEntryBase(BaseModel):
    customer_id: int
    transaction_type: TransactionType
    amount: Decimal
    description: Optional[str] = None
    reference_number: Optional[str] = None


class LedgerEntryCreate(LedgerEntryBase):
    pass


class LedgerEntryUpdate(BaseModel):
    transaction_type: Optional[TransactionType] = None
    amount: Optional[Decimal] = None
    description: Optional[str] = None
    reference_number: Optional[str] = None


class LedgerEntryInDB(LedgerEntryBase):
    id: int
    image_path: Optional[str] = None
    created_by: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class LedgerEntryResponse(LedgerEntryInDB):
    customer_name: Optional[str] = None
    created_by_name: Optional[str] = None

