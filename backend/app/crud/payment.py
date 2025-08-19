from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, desc, func
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal
from ..models.payment import Payment, PaymentStatus
from ..models.customer import Customer
from ..schemas.payment import PaymentCreate, PaymentUpdate


def get_payment(db: Session, payment_id: int, owner_id: int) -> Optional[Payment]:
    return db.query(Payment).join(Customer).filter(
        and_(
            Payment.id == payment_id,
            Customer.owner_id == owner_id
        )
    ).options(joinedload(Payment.customer)).first()


def get_payments(db: Session, owner_id: int, skip: int = 0, limit: int = 100) -> List[Payment]:
    return db.query(Payment).join(Customer).filter(
        Customer.owner_id == owner_id
    ).options(joinedload(Payment.customer)).order_by(desc(Payment.created_at)).offset(skip).limit(limit).all()


def get_customer_payments(db: Session, customer_id: int, owner_id: int, skip: int = 0, limit: int = 100) -> List[Payment]:
    return db.query(Payment).join(Customer).filter(
        and_(
            Payment.customer_id == customer_id,
            Customer.owner_id == owner_id
        )
    ).options(joinedload(Payment.customer)).order_by(desc(Payment.created_at)).offset(skip).limit(limit).all()


def create_payment(db: Session, payment: PaymentCreate, created_by: int, owner_id: int) -> Optional[Payment]:
    # Verify customer belongs to owner
    customer = db.query(Customer).filter(
        and_(Customer.id == payment.customer_id, Customer.owner_id == owner_id)
    ).first()
    
    if not customer:
        return None
    
    if payment.amount <= 0:
        raise ValueError("Payment amount must be positive")
    
    db_payment = Payment(
        **payment.dict(),
        created_by=created_by
    )
    db.add(db_payment)
    db.commit()
    db.refresh(db_payment)
    return db_payment


def update_payment(db: Session, payment_id: int, payment_update: PaymentUpdate, owner_id: int) -> Optional[Payment]:
    db_payment = db.query(Payment).join(Customer).filter(
        and_(
            Payment.id == payment_id,
            Customer.owner_id == owner_id
        )
    ).first()
    
    if not db_payment:
        return None
    
    update_data = payment_update.dict(exclude_unset=True)
    
    # Handle status changes
    if 'status' in update_data:
        if update_data['status'] == PaymentStatus.PAID and not db_payment.payment_date:
            update_data['payment_date'] = datetime.utcnow()
        elif update_data['status'] != PaymentStatus.PAID:
            update_data['payment_date'] = None
    
    # Handle paid amount changes
    if 'paid_amount' in update_data:
        if update_data['paid_amount'] >= db_payment.amount:
            update_data['status'] = PaymentStatus.PAID
            update_data['payment_date'] = datetime.utcnow()
        elif update_data['paid_amount'] > 0:
            update_data['status'] = PaymentStatus.PENDING
    
    for field, value in update_data.items():
        setattr(db_payment, field, value)
    
    db.commit()
    db.refresh(db_payment)
    return db_payment


def delete_payment(db: Session, payment_id: int, owner_id: int) -> bool:
    db_payment = db.query(Payment).join(Customer).filter(
        and_(
            Payment.id == payment_id,
            Customer.owner_id == owner_id
        )
    ).first()
    
    if db_payment:
        db.delete(db_payment)
        db.commit()
        return True
    return False


def get_payments_by_status(db: Session, owner_id: int, status: PaymentStatus, skip: int = 0, limit: int = 100) -> List[Payment]:
    return db.query(Payment).join(Customer).filter(
        and_(
            Customer.owner_id == owner_id,
            Payment.status == status
        )
    ).options(joinedload(Payment.customer)).order_by(desc(Payment.created_at)).offset(skip).limit(limit).all()


def get_overdue_payments(db: Session, owner_id: int, skip: int = 0, limit: int = 100) -> List[Payment]:
    today = date.today()
    return db.query(Payment).join(Customer).filter(
        and_(
            Customer.owner_id == owner_id,
            Payment.due_date < today,
            Payment.status.in_([PaymentStatus.PENDING, PaymentStatus.OVERDUE])
        )
    ).options(joinedload(Payment.customer)).order_by(desc(Payment.due_date)).offset(skip).limit(limit).all()


def update_overdue_payments(db: Session, owner_id: int) -> int:
    """Update payment status to overdue for payments past due date"""
    today = date.today()
    updated_count = db.query(Payment).join(Customer).filter(
        and_(
            Customer.owner_id == owner_id,
            Payment.due_date < today,
            Payment.status == PaymentStatus.PENDING
        )
    ).update({Payment.status: PaymentStatus.OVERDUE})
    
    db.commit()
    return updated_count


def record_partial_payment(db: Session, payment_id: int, amount: Decimal, owner_id: int) -> Optional[Payment]:
    """Record a partial payment"""
    db_payment = db.query(Payment).join(Customer).filter(
        and_(
            Payment.id == payment_id,
            Customer.owner_id == owner_id
        )
    ).first()
    
    if not db_payment:
        return None
    
    if amount <= 0:
        raise ValueError("Payment amount must be positive")
    
    if db_payment.paid_amount + amount > db_payment.amount:
        raise ValueError("Payment amount exceeds outstanding balance")
    
    db_payment.paid_amount += amount
    
    if db_payment.paid_amount >= db_payment.amount:
        db_payment.status = PaymentStatus.PAID
        db_payment.payment_date = datetime.utcnow()
    else:
        db_payment.status = PaymentStatus.PENDING
    
    db.commit()
    db.refresh(db_payment)
    return db_payment

