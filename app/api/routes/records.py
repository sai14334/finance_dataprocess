from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.db.database import get_db
from app.db.models import RecordType, User, UserRole
from app.schemas.common import PaginatedResponseMeta
from app.schemas.record import RecordCreate, RecordFilters, RecordListResponse, RecordResponse, RecordUpdate
from app.services.record_service import create_record, delete_record, get_record_by_id, list_records, update_record

router = APIRouter(prefix="/records", tags=["records"])
read_roles = require_roles({UserRole.ANALYST, UserRole.ADMIN})
admin_roles = require_roles({UserRole.ADMIN})


@router.get("", response_model=RecordListResponse)
def get_records(
    type: RecordType | None = Query(default=None),
    category: str | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    _current_user: User = Depends(read_roles),
    db: Session = Depends(get_db),
) -> RecordListResponse:
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="start_date cannot be greater than end_date",
        )

    filters = RecordFilters(
        type=type,
        category=category,
        start_date=start_date,
        end_date=end_date,
        page=page,
        page_size=page_size,
    )
    items, total = list_records(db, filters)
    return RecordListResponse(
        data=[RecordResponse.model_validate(item) for item in items],
        meta=PaginatedResponseMeta(page=page, page_size=page_size, total=total),
    )


@router.get("/{record_id}", response_model=RecordResponse)
def get_single_record(
    record_id: int,
    _current_user: User = Depends(read_roles),
    db: Session = Depends(get_db),
) -> RecordResponse:
    record = get_record_by_id(db, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    return RecordResponse.model_validate(record)


@router.post("", response_model=RecordResponse, status_code=status.HTTP_201_CREATED)
def create_new_record(
    payload: RecordCreate,
    current_user: User = Depends(admin_roles),
    db: Session = Depends(get_db),
) -> RecordResponse:
    created = create_record(db, payload, created_by_user_id=current_user.id)
    return RecordResponse.model_validate(created)


@router.put("/{record_id}", response_model=RecordResponse)
def update_existing_record(
    record_id: int,
    payload: RecordUpdate,
    _current_user: User = Depends(admin_roles),
    db: Session = Depends(get_db),
) -> RecordResponse:
    existing = get_record_by_id(db, record_id)
    if existing is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    updated = update_record(db, existing, payload)
    return RecordResponse.model_validate(updated)


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_existing_record(
    record_id: int,
    _current_user: User = Depends(admin_roles),
    db: Session = Depends(get_db),
) -> None:
    existing = get_record_by_id(db, record_id)
    if existing is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    delete_record(db, existing)
