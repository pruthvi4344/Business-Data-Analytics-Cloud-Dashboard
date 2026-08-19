from fastapi import APIRouter, Depends, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db

router = APIRouter(tags=["health"])


@router.get("/health", status_code=status.HTTP_200_OK)
async def health() -> dict:
    """Liveness probe — process is up. Does not touch the database."""
    return {"status": "ok"}


@router.get("/ready", status_code=status.HTTP_200_OK)
async def ready(db: AsyncSession = Depends(get_db)) -> dict:
    """Readiness probe — confirms the database connection is usable."""
    await db.execute(text("SELECT 1"))
    return {"status": "ready", "database": "connected"}
