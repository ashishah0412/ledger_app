from sqlalchemy.orm import Session
from sqlalchemy import func, extract, and_, desc, case
from typing import List
from datetime import datetime, date, timedelta
from decimal import Decimal
from ..models.customer import Customer
from ..models.ledger import LedgerEntry, TransactionType
from ..models.payment import Payment, PaymentStatus
from ..schemas.analytics import (
    AnalyticsSummary, MonthlyAnalytics, TopCustomer, 
    OverdueAccount, AnalyticsResponse
)


def get_analytics_summary(db: Session, owner_id: int) -> AnalyticsSummary:
    """Get overall analytics summary"""
    
    # Total receivables (positive customer balances)
    total_receivables = db.query(func.sum(Customer.balance)).filter(
        and_(Customer.owner_id == owner_id, Customer.balance > 0)
    ).scalar() or Decimal('0.00')
    
    # Total payables (negative customer balances - absolute value)
    total_payables = db.query(func.sum(func.abs(Customer.balance))).filter(
        and_(Customer.owner_id == owner_id, Customer.balance < 0)
    ).scalar() or Decimal('0.00')
    
    # Net balance
    net_balance = total_receivables - total_payables
    
    # Total customers
    total_customers = db.query(func.count(Customer.id)).filter(
        Customer.owner_id == owner_id
    ).scalar() or 0
    
    # Overdue payments
    today = date.today()
    overdue_payments = db.query(
        func.sum(Payment.amount - Payment.paid_amount),
        func.count(Payment.id)
    ).join(Customer).filter(
        and_(
            Customer.owner_id == owner_id,
            Payment.due_date < today,
            Payment.status.in_([PaymentStatus.PENDING, PaymentStatus.OVERDUE])
        )
    ).first()
    
    overdue_amount = overdue_payments[0] or Decimal('0.00')
    overdue_customers = overdue_payments[1] or 0
    
    return AnalyticsSummary(
        total_receivables=total_receivables,
        total_payables=total_payables,
        net_balance=net_balance,
        total_customers=total_customers,
        overdue_amount=overdue_amount,
        overdue_customers=overdue_customers
    )


def get_monthly_analytics(db: Session, owner_id: int, months: int = 12) -> List[MonthlyAnalytics]:
    """Get monthly analytics for the last N months"""
    
    # Calculate date range
    end_date = datetime.now().replace(day=1)  # First day of current month
    start_date = end_date - timedelta(days=months * 31)  # Approximate months back
    
    # Query monthly data
    monthly_data = db.query(
        extract('year', LedgerEntry.created_at).label('year'),
        extract('month', LedgerEntry.created_at).label('month'),
        func.sum(
            case(
                (LedgerEntry.transaction_type == TransactionType.CREDIT, LedgerEntry.amount),
                else_=0
            )
        ).label('total_credits'),
        func.sum(
            case(
                (LedgerEntry.transaction_type == TransactionType.DEBIT, LedgerEntry.amount),
                else_=0
            )
        ).label('total_debits'),
        func.count(LedgerEntry.id).label('transaction_count')
    ).join(Customer).filter(
        and_(
            Customer.owner_id == owner_id,
            LedgerEntry.created_at >= start_date
        )
    ).group_by(
        extract('year', LedgerEntry.created_at),
        extract('month', LedgerEntry.created_at)
    ).order_by(
        extract('year', LedgerEntry.created_at),
        extract('month', LedgerEntry.created_at)
    ).all()
    
    analytics = []
    for row in monthly_data:
        month_names = [
            "", "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ]
        
        total_credits = row.total_credits or Decimal('0.00')
        total_debits = row.total_debits or Decimal('0.00')
        
        analytics.append(MonthlyAnalytics(
            month=month_names[int(row.month)],
            year=int(row.year),
            total_credits=total_credits,
            total_debits=total_debits,
            net_flow=total_credits - total_debits,
            transaction_count=row.transaction_count or 0
        ))
    
    return analytics


def get_top_customers(db: Session, owner_id: int, limit: int = 10) -> List[TopCustomer]:
    """Get top customers by transaction volume"""
    
    top_customers = db.query(
        Customer.id,
        Customer.name,
        func.sum(LedgerEntry.amount).label('total_amount'),
        func.count(LedgerEntry.id).label('transaction_count')
    ).join(LedgerEntry).filter(
        Customer.owner_id == owner_id
    ).group_by(
        Customer.id, Customer.name
    ).order_by(
        desc('total_amount')
    ).limit(limit).all()
    
    return [
        TopCustomer(
            customer_id=row.id,
            customer_name=row.name,
            total_amount=row.total_amount or Decimal('0.00'),
            transaction_count=row.transaction_count or 0
        )
        for row in top_customers
    ]


def get_overdue_accounts(db: Session, owner_id: int, limit: int = 20) -> List[OverdueAccount]:
    """Get accounts with overdue payments"""
    
    today = date.today()
    
    overdue_accounts = db.query(
        Customer.id,
        Customer.name,
        func.sum(Payment.amount - Payment.paid_amount).label('overdue_amount'),
        func.min(Payment.due_date).label('earliest_due_date'),
        func.max(Payment.payment_date).label('last_payment_date')
    ).join(Payment).filter(
        and_(
            Customer.owner_id == owner_id,
            Payment.due_date < today,
            Payment.status.in_([PaymentStatus.PENDING, PaymentStatus.OVERDUE])
        )
    ).group_by(
        Customer.id, Customer.name
    ).order_by(
        desc('overdue_amount')
    ).limit(limit).all()
    
    accounts = []
    for row in overdue_accounts:
        days_overdue = (today - row.earliest_due_date).days if row.earliest_due_date else 0
        
        accounts.append(OverdueAccount(
            customer_id=row.id,
            customer_name=row.name,
            overdue_amount=row.overdue_amount or Decimal('0.00'),
            days_overdue=days_overdue,
            last_payment_date=row.last_payment_date
        ))
    
    return accounts


def get_complete_analytics(db: Session, owner_id: int) -> AnalyticsResponse:
    """Get complete analytics data"""
    
    summary = get_analytics_summary(db, owner_id)
    monthly_analytics = get_monthly_analytics(db, owner_id)
    top_customers = get_top_customers(db, owner_id)
    overdue_accounts = get_overdue_accounts(db, owner_id)
    
    return AnalyticsResponse(
        summary=summary,
        monthly_analytics=monthly_analytics,
        top_customers=top_customers,
        overdue_accounts=overdue_accounts
    )

