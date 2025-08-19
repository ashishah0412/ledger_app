from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..crud import customer as crud_customer
from ..schemas.customer import CustomerCreate, CustomerUpdate, CustomerResponse, CustomerWithBalance
from ..models.user import User
from .deps import get_current_active_user

router = APIRouter()


@router.get("/", response_model=List[CustomerResponse])
def read_customers(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = Query(None, description="Search customers by name"),
    balance_filter: Optional[str] = Query(None, description="Filter by balance: positive, negative, zero"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Retrieve customers"""
    if search:
        customers = crud_customer.get_customers_by_search(
            db, owner_id=current_user.id, search_term=search, skip=skip, limit=limit
        )
    elif balance_filter:
        customers = crud_customer.get_customers_with_balance(
            db, owner_id=current_user.id, balance_filter=balance_filter
        )
    else:
        customers = crud_customer.get_customers(
            db, owner_id=current_user.id, skip=skip, limit=limit
        )
    return customers


@router.post("/", response_model=CustomerResponse)
def create_customer(
    customer: CustomerCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Create new customer"""
    return crud_customer.create_customer(db=db, customer=customer, owner_id=current_user.id)


@router.get("/{customer_id}", response_model=CustomerResponse)
def read_customer(
    customer_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get customer by ID"""
    customer = crud_customer.get_customer(db, customer_id=customer_id, owner_id=current_user.id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: int,
    customer: CustomerUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Update customer"""
    db_customer = crud_customer.update_customer(
        db, customer_id=customer_id, customer_update=customer, owner_id=current_user.id
    )
    if not db_customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return db_customer


@router.delete("/{customer_id}")
def delete_customer(
    customer_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Delete customer"""
    success = crud_customer.delete_customer(db, customer_id=customer_id, owner_id=current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"message": "Customer deleted successfully"}


@router.get("/{customer_id}/balance", response_model=CustomerWithBalance)
def get_customer_balance(
    customer_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get customer balance details"""
    customer = crud_customer.get_customer(db, customer_id=customer_id, owner_id=current_user.id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Calculate outstanding and overdue amounts
    # This would typically involve querying payments and ledger entries
    # For now, we'll return the basic customer data
    return CustomerWithBalance(
        **customer.__dict__,
        outstanding_amount=customer.balance if customer.balance > 0 else 0,
        overdue_amount=0  # Would be calculated based on overdue payments
    )

