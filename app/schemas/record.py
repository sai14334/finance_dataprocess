from datetime import date as dt_date
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.db.models import RecordType
from app.schemas.common import PaginatedResponseMeta


class RecordCreate(BaseModel):
    amount: Decimal = Field(..., gt=0)
    type: RecordType
    category: str = Field(..., min_length=2, max_length=80)
    date: dt_date
    notes: str | None = Field(default=None, max_length=500)


class RecordUpdate(BaseModel):
    amount: Decimal | None = Field(default=None, gt=0)
    type: RecordType | None = None
    category: str | None = Field(default=None, min_length=2, max_length=80)
    date: dt_date | None = None
    notes: str | None = Field(default=None, max_length=500)


class RecordResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    amount: Decimal
    type: RecordType
    category: str
    date: dt_date
    notes: str | None
    created_by_user_id: int
    created_at: datetime
    updated_at: datetime


class RecordFilters(BaseModel):
    type: RecordType | None = None
    category: str | None = None
    start_date: dt_date | None = None
    end_date: dt_date | None = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)

    @model_validator(mode="after")
    def validate_date_range(self) -> "RecordFilters":
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("start_date cannot be greater than end_date")
        return self


class RecordListResponse(BaseModel):
    data: list[RecordResponse]
    meta: PaginatedResponseMeta
