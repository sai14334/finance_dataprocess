from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.models import FinancialRecord, RecordType, User, UserRole


def ensure_sample_data(db: Session) -> None:
    existing = db.scalar(select(FinancialRecord.id))
    if existing:
        return

    analyst = User(
        username="analyst_demo",
        full_name="Analyst Demo",
        hashed_password=hash_password("analyst123"),
        role=UserRole.ANALYST,
        is_active=True,
    )
    viewer = User(
        username="viewer_demo",
        full_name="Viewer Demo",
        hashed_password=hash_password("viewer123"),
        role=UserRole.VIEWER,
        is_active=True,
    )
    db.add_all([analyst, viewer])
    db.commit()

    records = [
        FinancialRecord(
            amount=Decimal("3200.00"),
            type=RecordType.INCOME,
            category="salary",
            date=date.today() - timedelta(days=20),
            notes="Monthly salary",
            created_by_user_id=analyst.id,
        ),
        FinancialRecord(
            amount=Decimal("120.50"),
            type=RecordType.EXPENSE,
            category="utilities",
            date=date.today() - timedelta(days=14),
            notes="Electricity bill",
            created_by_user_id=analyst.id,
        ),
        FinancialRecord(
            amount=Decimal("60.00"),
            type=RecordType.EXPENSE,
            category="transport",
            date=date.today() - timedelta(days=7),
            notes="Fuel",
            created_by_user_id=analyst.id,
        ),
        FinancialRecord(
            amount=Decimal("450.00"),
            type=RecordType.INCOME,
            category="freelance",
            date=date.today() - timedelta(days=3),
            notes="Freelance project",
            created_by_user_id=analyst.id,
        ),
    ]
    db.add_all(records)
    db.commit()
