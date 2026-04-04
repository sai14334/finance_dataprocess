from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.db.database import get_db
from app.db.models import User, UserRole
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.services.user_service import create_user, get_user_by_id, get_user_by_username, list_users, update_user

router = APIRouter(prefix="/users", tags=["users"])
admin_required = require_roles({UserRole.ADMIN})


@router.get("", response_model=list[UserResponse])
def get_users(
    _current_user: User = Depends(admin_required),
    db: Session = Depends(get_db),
) -> list[User]:
    return list_users(db)


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_new_user(
    payload: UserCreate,
    _current_user: User = Depends(admin_required),
    db: Session = Depends(get_db),
) -> User:
    existing = get_user_by_username(db, payload.username)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists",
        )
    return create_user(db, payload)


@router.patch("/{user_id}", response_model=UserResponse)
def update_existing_user(
    user_id: int,
    payload: UserUpdate,
    _current_user: User = Depends(admin_required),
    db: Session = Depends(get_db),
) -> User:
    target = get_user_by_id(db, user_id)
    if target is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return update_user(db, target, payload)


@router.get("/{user_id}", response_model=UserResponse)
def get_single_user(
    user_id: int,
    _current_user: User = Depends(admin_required),
    db: Session = Depends(get_db),
) -> User:
    target = get_user_by_id(db, user_id)
    if target is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return target
