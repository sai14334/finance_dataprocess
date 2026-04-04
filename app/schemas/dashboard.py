from datetime import date as dt_date
from decimal import Decimal

from pydantic import BaseModel

from app.db.models import RecordType


class CategoryTotal(BaseModel):
    category: str
    total: Decimal


class RecentActivityItem(BaseModel):
    id: int
    amount: Decimal
    type: RecordType
    category: str
    date: dt_date
    notes: str | None


class MonthlyTrend(BaseModel):
    month: str
    income: Decimal
    expense: Decimal
    net: Decimal


class DashboardSummary(BaseModel):
    total_income: Decimal
    total_expenses: Decimal
    net_balance: Decimal
    category_totals: list[CategoryTotal]
    recent_activity: list[RecentActivityItem]
