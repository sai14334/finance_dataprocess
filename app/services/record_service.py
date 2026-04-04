from datetime import date
from decimal import Decimal

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.db.models import FinancialRecord, RecordType
from app.schemas.record import RecordCreate, RecordFilters, RecordUpdate


def create_record(db: Session, payload: RecordCreate, created_by_user_id: int) -> FinancialRecord:
    record = FinancialRecord(
        amount=payload.amount,
        type=payload.type,
        category=payload.category,
        date=payload.date,
        notes=payload.notes,
        created_by_user_id=created_by_user_id,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_record_by_id(db: Session, record_id: int) -> FinancialRecord | None:
    return db.get(FinancialRecord, record_id)


def _apply_filters(stmt: Select[tuple[FinancialRecord]], filters: RecordFilters) -> Select[tuple[FinancialRecord]]:
    if filters.type is not None:
        stmt = stmt.where(FinancialRecord.type == filters.type)
    if filters.category is not None:
        stmt = stmt.where(FinancialRecord.category == filters.category)
    if filters.start_date is not None:
        stmt = stmt.where(FinancialRecord.date >= filters.start_date)
    if filters.end_date is not None:
        stmt = stmt.where(FinancialRecord.date <= filters.end_date)
    return stmt


def list_records(db: Session, filters: RecordFilters) -> tuple[list[FinancialRecord], int]:
    stmt = select(FinancialRecord)
    stmt = _apply_filters(stmt, filters)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0

    rows = list(
        db.scalars(
            stmt.order_by(FinancialRecord.date.desc(), FinancialRecord.id.desc())
            .offset((filters.page - 1) * filters.page_size)
            .limit(filters.page_size)
        ).all()
    )
    return rows, int(total)


def update_record(db: Session, record: FinancialRecord, payload: RecordUpdate) -> FinancialRecord:
    if payload.amount is not None:
        record.amount = payload.amount
    if payload.type is not None:
        record.type = payload.type
    if payload.category is not None:
        record.category = payload.category
    if payload.date is not None:
        record.date = payload.date
    if payload.notes is not None:
        record.notes = payload.notes

    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def delete_record(db: Session, record: FinancialRecord) -> None:
    db.delete(record)
    db.commit()
