from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import FinancialRecord, RecordType
from app.schemas.dashboard import CategoryTotal, DashboardSummary, MonthlyTrend, RecentActivityItem


def get_dashboard_summary(db: Session, recent_limit: int = 10) -> DashboardSummary:
    income = db.scalar(
        select(func.coalesce(func.sum(FinancialRecord.amount), 0)).where(
            FinancialRecord.type == RecordType.INCOME
        )
    )
    expenses = db.scalar(
        select(func.coalesce(func.sum(FinancialRecord.amount), 0)).where(
            FinancialRecord.type == RecordType.EXPENSE
        )
    )

    category_rows = db.execute(
        select(
            FinancialRecord.category,
            func.coalesce(func.sum(FinancialRecord.amount), 0).label("total"),
        )
        .where(FinancialRecord.type == RecordType.EXPENSE)
        .group_by(FinancialRecord.category)
        .order_by(func.sum(FinancialRecord.amount).desc())
    ).all()

    recent_rows = list(
        db.scalars(
            select(FinancialRecord)
            .order_by(FinancialRecord.date.desc(), FinancialRecord.id.desc())
            .limit(recent_limit)
        ).all()
    )

    category_totals = [
        CategoryTotal(category=row.category, total=Decimal(row.total)) for row in category_rows
    ]
    recent_activity = [
        RecentActivityItem(
            id=row.id,
            amount=row.amount,
            type=row.type,
            category=row.category,
            date=row.date,
            notes=row.notes,
        )
        for row in recent_rows
    ]

    return DashboardSummary(
        total_income=Decimal(income or 0),
        total_expenses=Decimal(expenses or 0),
        net_balance=Decimal(income or 0) - Decimal(expenses or 0),
        category_totals=category_totals,
        recent_activity=recent_activity,
    )


def get_monthly_trends(db: Session, months: int = 6) -> list[MonthlyTrend]:
    rows = db.execute(
        select(
            func.strftime("%Y-%m", FinancialRecord.date).label("month"),
            FinancialRecord.type,
            func.coalesce(func.sum(FinancialRecord.amount), 0).label("total"),
        )
        .group_by("month", FinancialRecord.type)
        .order_by("month")
    ).all()

    grouped: dict[str, dict[RecordType, Decimal]] = {}
    for row in rows:
        month_value = str(row.month)
        if month_value not in grouped:
            grouped[month_value] = {RecordType.INCOME: Decimal("0"), RecordType.EXPENSE: Decimal("0")}
        grouped[month_value][row.type] = Decimal(row.total)

    recent_months = sorted(grouped.keys())[-months:]
    trends: list[MonthlyTrend] = []
    for month in recent_months:
        income = grouped[month][RecordType.INCOME]
        expense = grouped[month][RecordType.EXPENSE]
        trends.append(
            MonthlyTrend(
                month=month,
                income=income,
                expense=expense,
                net=income - expense,
            )
        )
    return trends
