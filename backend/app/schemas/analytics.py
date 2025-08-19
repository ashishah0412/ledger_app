from pydantic import BaseModel
from typing import List, Optional
from decimal import Decimal
from datetime import datetime


class AnalyticsSummary(BaseModel):
    total_receivables: Decimal
    total_payables: Decimal
    net_balance: Decimal
    total_customers: int
    overdue_amount: Decimal
    overdue_customers: int


class MonthlyAnalytics(BaseModel):
    month: str
    year: int
    total_credits: Decimal
    total_debits: Decimal
    net_flow: Decimal
    transaction_count: int


class TopCustomer(BaseModel):
    customer_id: int
    customer_name: str
    total_amount: Decimal
    transaction_count: int


class OverdueAccount(BaseModel):
    customer_id: int
    customer_name: str
    overdue_amount: Decimal
    days_overdue: int
    last_payment_date: Optional[datetime] = None


class AnalyticsResponse(BaseModel):
    summary: AnalyticsSummary
    monthly_analytics: List[MonthlyAnalytics]
    top_customers: List[TopCustomer]
    overdue_accounts: List[OverdueAccount]

