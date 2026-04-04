from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.db.database import Base, engine
from app.db.models import User, UserRole
from app.services.seed_data import ensure_sample_data


def init_db() -> None:
    Base.metadata.create_all(bind=engine)



def ensure_bootstrap_admin(db: Session) -> None:
    existing_admin = db.scalar(
        select(User).where(User.username == settings.bootstrap_admin_username)
    )
    if existing_admin:
        return

    admin = User(
        username=settings.bootstrap_admin_username,
        full_name="System Admin",
        hashed_password=hash_password(settings.bootstrap_admin_password),
        role=UserRole.ADMIN,
        is_active=True,
    )
    db.add(admin)
    db.commit()


def seed_if_enabled(db: Session) -> None:
    if settings.seed_sample_data:
        ensure_sample_data(db)
