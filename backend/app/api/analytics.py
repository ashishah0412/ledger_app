from typing import Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..crud import analytics as crud_analytics
from ..schemas.analytics import AnalyticsResponse, AnalyticsSummary, MonthlyAnalytics, TopCustomer, OverdueAccount
from ..models.user import User
from .deps import get_current_active_user

router = APIRouter()


@router.get("/", response_model=AnalyticsResponse)
def get_complete_analytics(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get complete analytics data"""
    return crud_analytics.get_complete_analytics(db, owner_id=current_user.id)


@router.get("/summary", response_model=AnalyticsSummary)
def get_analytics_summary(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get analytics summary"""
    return crud_analytics.get_analytics_summary(db, owner_id=current_user.id)


@router.get("/monthly")
def get_monthly_analytics(
    months: int = Query(12, description="Number of months to include", ge=1, le=24),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get monthly analytics"""
    return crud_analytics.get_monthly_analytics(db, owner_id=current_user.id, months=months)


@router.get("/top-customers")
def get_top_customers(
    limit: int = Query(10, description="Number of top customers to return", ge=1, le=50),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get top customers by transaction volume"""
    return crud_analytics.get_top_customers(db, owner_id=current_user.id, limit=limit)


@router.get("/overdue-accounts")
def get_overdue_accounts(
    limit: int = Query(20, description="Number of overdue accounts to return", ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get accounts with overdue payments"""
    return crud_analytics.get_overdue_accounts(db, owner_id=current_user.id, limit=limit)

