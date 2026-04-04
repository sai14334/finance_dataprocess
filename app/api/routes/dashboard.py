from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.db.database import get_db
from app.db.models import User, UserRole
from app.schemas.dashboard import DashboardSummary, MonthlyTrend
from app.services.dashboard_service import get_dashboard_summary, get_monthly_trends

router = APIRouter(prefix="/dashboard", tags=["dashboard"])
summary_roles = require_roles({UserRole.VIEWER, UserRole.ANALYST, UserRole.ADMIN})


@router.get("/summary", response_model=DashboardSummary)
def summary(
    recent_limit: int = Query(default=10, ge=1, le=100),
    _current_user: User = Depends(summary_roles),
    db: Session = Depends(get_db),
) -> DashboardSummary:
    return get_dashboard_summary(db, recent_limit=recent_limit)


@router.get("/trends/monthly", response_model=list[MonthlyTrend])
def monthly_trends(
    months: int = Query(default=6, ge=1, le=24),
    _current_user: User = Depends(summary_roles),
    db: Session = Depends(get_db),
) -> list[MonthlyTrend]:
    return get_monthly_trends(db, months=months)
