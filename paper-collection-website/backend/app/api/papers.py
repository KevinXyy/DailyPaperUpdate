from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import date

from app.db import get_db
from app.schemas.paper import PaperListResponse, Paper, PaperDetail
from app.services.arxiv_collector import ArXivCollector
import json


router = APIRouter(prefix="/api/papers", tags=["papers"])


@router.get("/latest", response_model=PaperListResponse)
async def get_latest_papers(
    skip: int = Query(0, ge=0, description="Number of papers to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of papers to return"),
    category: Optional[str] = Query(None, description="Filter by category"),
    db: AsyncSession = Depends(get_db),
):
    """
    Get the most recent papers.
    Supports pagination and category filtering.
    """
    collector = ArXivCollector()
    try:
        papers, total = await collector.get_latest_papers(db, skip, limit, category)

        # Convert to response format
        paper_list = []
        for paper in papers:
            paper_dict = paper.to_dict()
            paper_list.append(Paper(**paper_dict))

        has_more = skip + limit < total

        return PaperListResponse(
            papers=paper_list,
            total=total,
            has_more=has_more
        )
    finally:
        await collector.close()


@router.get("/", response_model=PaperListResponse)
async def get_papers_by_date(
    paper_date: date = Query(..., description="Date in YYYY-MM-DD format"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """
    Get papers for a specific date.
    Returns empty list if no papers found for the date.
    """
    collector = ArXivCollector()
    try:
        papers, total = await collector.get_papers_by_date(db, paper_date, skip, limit, category)

        # Convert to response format
        paper_list = []
        for paper in papers:
            paper_dict = paper.to_dict()
            paper_list.append(Paper(**paper_dict))

        has_more = skip + limit < total

        return PaperListResponse(
            papers=paper_list,
            total=total,
            has_more=has_more
        )
    finally:
        await collector.close()


@router.get("/{arxiv_id}", response_model=PaperDetail)
async def get_paper_detail(
    arxiv_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get detailed information about a specific paper."""
    from sqlalchemy import select
    from app.models.paper import Paper

    result = await db.execute(select(Paper).where(Paper.arxiv_id == arxiv_id))
    paper = result.scalar_one_or_none()

    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    return PaperDetail(**paper.to_dict())


@router.get("/search/results", response_model=PaperListResponse)
async def search_papers(
    query: str = Query(..., min_length=3, description="Search query"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """
    Full-text search across paper titles and abstracts.
    Simple implementation using LIKE queries.
    """
    from sqlalchemy import select, or_
    from app.models.paper import Paper

    # Simple search using LIKE (can be improved with full-text search)
    search_pattern = f"%{query}%"
    search_query = select(Paper).where(
        or_(
            Paper.title.ilike(search_pattern),
            Paper.abstract.ilike(search_pattern)
        )
    )

    # Get total count
    from sqlalchemy import func
    count_query = select(func.count()).select_from(
        select(Paper).where(
            or_(
                Paper.title.ilike(search_pattern),
                Paper.abstract.ilike(search_pattern)
            )
        ).subquery()
    )

    result = await db.execute(count_query)
    total = result.scalar() or 0

    # Get papers with pagination
    search_query = search_query.order_by(Paper.published_date.desc()).offset(skip).limit(limit)
    result = await db.execute(search_query)
    papers = result.scalars().all()

    # Convert to response format
    paper_list = []
    for paper in papers:
        paper_dict = paper.to_dict()
        paper_list.append(Paper(**paper_dict))

    has_more = skip + limit < total

    return PaperListResponse(
        papers=paper_list,
        total=total,
        has_more=has_more
    )
