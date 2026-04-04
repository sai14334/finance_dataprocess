from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import auth, dashboard, records, users
from app.core.config import settings
from app.db.database import SessionLocal
from app.services.bootstrap import ensure_bootstrap_admin, init_db, seed_if_enabled


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    with SessionLocal() as db:
        ensure_bootstrap_admin(db)
        seed_if_enabled(db)
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(records.router)
app.include_router(dashboard.router)
