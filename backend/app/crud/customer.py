from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import Optional, List
from decimal import Decimal
from ..models.customer import Customer
from ..schemas.customer import CustomerCreate, CustomerUpdate


def get_customer(db: Session, customer_id: int, owner_id: int) -> Optional[Customer]:
    return db.query(Customer).filter(
        and_(Customer.id == customer_id, Customer.owner_id == owner_id)
    ).first()


def get_customers(db: Session, owner_id: int, skip: int = 0, limit: int = 100) -> List[Customer]:
    return db.query(Customer).filter(Customer.owner_id == owner_id).offset(skip).limit(limit).all()


def get_customers_by_search(db: Session, owner_id: int, search_term: str, skip: int = 0, limit: int = 100) -> List[Customer]:
    return db.query(Customer).filter(
        and_(
            Customer.owner_id == owner_id,
            Customer.name.contains(search_term)
        )
    ).offset(skip).limit(limit).all()


def create_customer(db: Session, customer: CustomerCreate, owner_id: int) -> Customer:
    db_customer = Customer(
        **customer.dict(),
        owner_id=owner_id
    )
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer


def update_customer(db: Session, customer_id: int, customer_update: CustomerUpdate, owner_id: int) -> Optional[Customer]:
    db_customer = db.query(Customer).filter(
        and_(Customer.id == customer_id, Customer.owner_id == owner_id)
    ).first()
    if db_customer:
        update_data = customer_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_customer, field, value)
        db.commit()
        db.refresh(db_customer)
    return db_customer


def delete_customer(db: Session, customer_id: int, owner_id: int) -> bool:
    db_customer = db.query(Customer).filter(
        and_(Customer.id == customer_id, Customer.owner_id == owner_id)
    ).first()
    if db_customer:
        db.delete(db_customer)
        db.commit()
        return True
    return False


def update_customer_balance(db: Session, customer_id: int, amount: Decimal, owner_id: int) -> Optional[Customer]:
    db_customer = db.query(Customer).filter(
        and_(Customer.id == customer_id, Customer.owner_id == owner_id)
    ).first()
    if db_customer:
        db_customer.balance += amount
        db.commit()
        db.refresh(db_customer)
    return db_customer


def get_customers_with_balance(db: Session, owner_id: int, balance_filter: str = None) -> List[Customer]:
    query = db.query(Customer).filter(Customer.owner_id == owner_id)
    
    if balance_filter == "positive":
        query = query.filter(Customer.balance > 0)
    elif balance_filter == "negative":
        query = query.filter(Customer.balance < 0)
    elif balance_filter == "zero":
        query = query.filter(Customer.balance == 0)
    
    return query.all()

