from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.schemas.date import AvailableDate, DateRange
from app.services.arxiv_collector import ArXivCollector


router = APIRouter(prefix="/api/dates", tags=["dates"])


@router.get("/", response_model=list[AvailableDate])
async def get_available_dates(
    limit: int = Query(30, ge=1, le=365, description="Number of recent dates"),
    db: AsyncSession = Depends(get_db),
):
    """
    Get list of dates with available paper collections.
    Returns dates in descending order (newest first).
    """
    collector = ArXivCollector()
    try:
        dates = await collector.get_available_dates(db, limit)
        return [AvailableDate(**d) for d in dates]
    finally:
        await collector.close()


@router.get("/range", response_model=DateRange)
async def get_date_range(
    db: AsyncSession = Depends(get_db),
):
    """
    Get the earliest and latest available collection dates.
    Useful for calendar component initialization.
    """
    collector = ArXivCollector()
    try:
        range_data = await collector.get_date_range(db)
        return DateRange(**range_data)
    finally:
        await collector.close()
