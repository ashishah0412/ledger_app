from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from decimal import Decimal

from ..db.database import get_db
from ..crud import payment as crud_payment
from ..schemas.payment import PaymentCreate, PaymentUpdate, PaymentResponse
from ..models.user import User
from ..models.payment import PaymentStatus
from .deps import get_current_active_user

router = APIRouter()


@router.get("/", response_model=List[PaymentResponse])
def read_payments(
    skip: int = 0,
    limit: int = 100,
    status: Optional[PaymentStatus] = Query(None, description="Filter by payment status"),
    overdue_only: bool = Query(False, description="Show only overdue payments"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Retrieve payments"""
    if overdue_only:
        payments = crud_payment.get_overdue_payments(
            db, owner_id=current_user.id, skip=skip, limit=limit
        )
    elif status:
        payments = crud_payment.get_payments_by_status(
            db, owner_id=current_user.id, status=status, skip=skip, limit=limit
        )
    else:
        payments = crud_payment.get_payments(
            db, owner_id=current_user.id, skip=skip, limit=limit
        )
    
    # Add customer and user names to response
    response_payments = []
    for payment in payments:
        payment_dict = payment.__dict__.copy()
        payment_dict['customer_name'] = payment.customer.name if payment.customer else None
        payment_dict['created_by_name'] = payment.created_by_user.full_name if payment.created_by_user else None
        payment_dict['remaining_amount'] = payment.amount - payment.paid_amount
        response_payments.append(PaymentResponse(**payment_dict))
    
    return response_payments


@router.post("/", response_model=PaymentResponse)
def create_payment(
    payment: PaymentCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Create new payment"""
    try:
        db_payment = crud_payment.create_payment(
            db=db, payment=payment, created_by=current_user.id, owner_id=current_user.id
        )
        if not db_payment:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        # Add customer and user names to response
        payment_dict = db_payment.__dict__.copy()
        payment_dict['customer_name'] = db_payment.customer.name if db_payment.customer else None
        payment_dict['created_by_name'] = current_user.full_name
        payment_dict['remaining_amount'] = db_payment.amount - db_payment.paid_amount
        
        return PaymentResponse(**payment_dict)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/customer/{customer_id}", response_model=List[PaymentResponse])
def read_customer_payments(
    customer_id: int,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get payments for a specific customer"""
    payments = crud_payment.get_customer_payments(
        db, customer_id=customer_id, owner_id=current_user.id, skip=skip, limit=limit
    )
    
    # Add customer and user names to response
    response_payments = []
    for payment in payments:
        payment_dict = payment.__dict__.copy()
        payment_dict['customer_name'] = payment.customer.name if payment.customer else None
        payment_dict['created_by_name'] = payment.created_by_user.full_name if payment.created_by_user else None
        payment_dict['remaining_amount'] = payment.amount - payment.paid_amount
        response_payments.append(PaymentResponse(**payment_dict))
    
    return response_payments


@router.get("/{payment_id}", response_model=PaymentResponse)
def read_payment(
    payment_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get payment by ID"""
    payment = crud_payment.get_payment(db, payment_id=payment_id, owner_id=current_user.id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    # Add customer and user names to response
    payment_dict = payment.__dict__.copy()
    payment_dict['customer_name'] = payment.customer.name if payment.customer else None
    payment_dict['created_by_name'] = payment.created_by_user.full_name if payment.created_by_user else None
    payment_dict['remaining_amount'] = payment.amount - payment.paid_amount
    
    return PaymentResponse(**payment_dict)


@router.put("/{payment_id}", response_model=PaymentResponse)
def update_payment(
    payment_id: int,
    payment: PaymentUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Update payment"""
    db_payment = crud_payment.update_payment(
        db, payment_id=payment_id, payment_update=payment, owner_id=current_user.id
    )
    if not db_payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    # Add customer and user names to response
    payment_dict = db_payment.__dict__.copy()
    payment_dict['customer_name'] = db_payment.customer.name if db_payment.customer else None
    payment_dict['created_by_name'] = db_payment.created_by_user.full_name if db_payment.created_by_user else None
    payment_dict['remaining_amount'] = db_payment.amount - db_payment.paid_amount
    
    return PaymentResponse(**payment_dict)


@router.delete("/{payment_id}")
def delete_payment(
    payment_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Delete payment"""
    success = crud_payment.delete_payment(db, payment_id=payment_id, owner_id=current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Payment not found")
    return {"message": "Payment deleted successfully"}


@router.post("/{payment_id}/record-payment", response_model=PaymentResponse)
def record_partial_payment(
    payment_id: int,
    amount: Decimal,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Record a partial payment"""
    try:
        db_payment = crud_payment.record_partial_payment(
            db, payment_id=payment_id, amount=amount, owner_id=current_user.id
        )
        if not db_payment:
            raise HTTPException(status_code=404, detail="Payment not found")
        
        # Add customer and user names to response
        payment_dict = db_payment.__dict__.copy()
        payment_dict['customer_name'] = db_payment.customer.name if db_payment.customer else None
        payment_dict['created_by_name'] = db_payment.created_by_user.full_name if db_payment.created_by_user else None
        payment_dict['remaining_amount'] = db_payment.amount - db_payment.paid_amount
        
        return PaymentResponse(**payment_dict)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/update-overdue")
def update_overdue_payments(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Update payment status to overdue for payments past due date"""
    updated_count = crud_payment.update_overdue_payments(db, owner_id=current_user.id)
    return {"message": f"Updated {updated_count} payments to overdue status"}

