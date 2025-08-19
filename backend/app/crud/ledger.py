from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, desc
from typing import Optional, List
from decimal import Decimal
from ..models.ledger import LedgerEntry, TransactionType
from ..models.customer import Customer
from ..schemas.ledger import LedgerEntryCreate, LedgerEntryUpdate


def get_ledger_entry(db: Session, entry_id: int, owner_id: int) -> Optional[LedgerEntry]:
    return db.query(LedgerEntry).join(Customer).filter(
        and_(
            LedgerEntry.id == entry_id,
            Customer.owner_id == owner_id
        )
    ).options(joinedload(LedgerEntry.customer)).first()


def get_ledger_entries(db: Session, owner_id: int, skip: int = 0, limit: int = 100) -> List[LedgerEntry]:
    return db.query(LedgerEntry).join(Customer).filter(
        Customer.owner_id == owner_id
    ).options(joinedload(LedgerEntry.customer)).order_by(desc(LedgerEntry.created_at)).offset(skip).limit(limit).all()


def get_customer_ledger_entries(db: Session, customer_id: int, owner_id: int, skip: int = 0, limit: int = 100) -> List[LedgerEntry]:
    return db.query(LedgerEntry).join(Customer).filter(
        and_(
            LedgerEntry.customer_id == customer_id,
            Customer.owner_id == owner_id
        )
    ).options(joinedload(LedgerEntry.customer)).order_by(desc(LedgerEntry.created_at)).offset(skip).limit(limit).all()


def create_ledger_entry(db: Session, entry: LedgerEntryCreate, created_by: int, owner_id: int) -> Optional[LedgerEntry]:
    # Verify customer belongs to owner
    customer = db.query(Customer).filter(
        and_(Customer.id == entry.customer_id, Customer.owner_id == owner_id)
    ).first()
    
    if not customer:
        return None
    
    # Validate business rules
    if entry.amount <= 0:
        raise ValueError("Transaction amount must be positive")
    
    # Check if this would create negative balance
    if entry.transaction_type == TransactionType.DEBIT:
        if customer.balance - entry.amount < 0:
            raise ValueError("Transaction would result in negative balance")
    
    db_entry = LedgerEntry(
        **entry.dict(),
        created_by=created_by
    )
    db.add(db_entry)
    
    # Update customer balance
    if entry.transaction_type == TransactionType.CREDIT:
        customer.balance += entry.amount
    else:  # DEBIT
        customer.balance -= entry.amount
    
    db.commit()
    db.refresh(db_entry)
    return db_entry


def update_ledger_entry(db: Session, entry_id: int, entry_update: LedgerEntryUpdate, owner_id: int) -> Optional[LedgerEntry]:
    db_entry = db.query(LedgerEntry).join(Customer).filter(
        and_(
            LedgerEntry.id == entry_id,
            Customer.owner_id == owner_id
        )
    ).first()
    
    if not db_entry:
        return None
    
    # Store old values for balance adjustment
    old_amount = db_entry.amount
    old_type = db_entry.transaction_type
    
    # Update entry
    update_data = entry_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_entry, field, value)
    
    # Adjust customer balance if amount or type changed
    if 'amount' in update_data or 'transaction_type' in update_data:
        customer = db.query(Customer).filter(Customer.id == db_entry.customer_id).first()
        
        # Reverse old transaction
        if old_type == TransactionType.CREDIT:
            customer.balance -= old_amount
        else:
            customer.balance += old_amount
        
        # Apply new transaction
        if db_entry.transaction_type == TransactionType.CREDIT:
            customer.balance += db_entry.amount
        else:
            customer.balance -= db_entry.amount
        
        # Check for negative balance
        if customer.balance < 0:
            raise ValueError("Transaction would result in negative balance")
    
    db.commit()
    db.refresh(db_entry)
    return db_entry


def delete_ledger_entry(db: Session, entry_id: int, owner_id: int) -> bool:
    db_entry = db.query(LedgerEntry).join(Customer).filter(
        and_(
            LedgerEntry.id == entry_id,
            Customer.owner_id == owner_id
        )
    ).first()
    
    if not db_entry:
        return False
    
    # Reverse the transaction from customer balance
    customer = db.query(Customer).filter(Customer.id == db_entry.customer_id).first()
    if db_entry.transaction_type == TransactionType.CREDIT:
        customer.balance -= db_entry.amount
    else:
        customer.balance += db_entry.amount
    
    db.delete(db_entry)
    db.commit()
    return True


def get_ledger_entries_by_type(db: Session, owner_id: int, transaction_type: TransactionType, skip: int = 0, limit: int = 100) -> List[LedgerEntry]:
    return db.query(LedgerEntry).join(Customer).filter(
        and_(
            Customer.owner_id == owner_id,
            LedgerEntry.transaction_type == transaction_type
        )
    ).options(joinedload(LedgerEntry.customer)).order_by(desc(LedgerEntry.created_at)).offset(skip).limit(limit).all()

