import httpx
import feedparser
import json
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.paper import Paper
from app.models.collection_log import CollectionLog


class ArXivCollector:
    """Service for collecting papers from arXiv API."""

    BASE_URL = "https://export.arxiv.org/api/query"

    # Categories to fetch
    CATEGORIES = {
        "cs.AI": "Artificial Intelligence",
        "cs.LG": "Machine Learning",
        "cs.CV": "Computer Vision",
        "cs.GR": "Graphics (3DCG)",
        "cs.CL": "Computation and Language",
        "cs.NE": "Neural and Evolutionary Computing",
        "cs.RO": "Robotics",
        "cs.SY": "Systems and Control",
    }

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0, trust_env=False)

    async def fetch_papers_by_date(
        self, target_date: date, max_results: int = 1000
    ) -> List[Dict[str, Any]]:
        """
        Fetch papers published around a specific date from arXiv.

        Note: arXiv API doesn't support precise date filtering, so we fetch
        recent papers and filter by date.

        Args:
            target_date: Date to fetch papers for
            max_results: Maximum number of results to fetch

        Returns:
            List of paper dictionaries
        """
        # Build search query for categories
        category_query = " OR ".join([f"cat:{cat}" for cat in self.CATEGORIES.keys()])

        # We'll fetch recent papers (last 3 days) and filter
        # This is a workaround since arXiv doesn't have precise date filtering
        search_query = f"({category_query})"

        params = {
            "search_query": search_query,
            "start": 0,
            "max_results": max_results,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        }

        try:
            response = await self.client.get(self.BASE_URL, params=params)
            response.raise_for_status()

            # Parse Atom feed
            feed = feedparser.parse(response.content)

            papers = []
            for entry in feed.entries:
                paper = self._parse_arxiv_entry(entry)
                if paper and paper["published_date"] == target_date:
                    papers.append(paper)

            return papers

        except httpx.HTTPError as e:
            print(f"Error fetching from arXiv: {e}")
            return []

    def _parse_arxiv_entry(self, entry: Any) -> Optional[Dict[str, Any]]:
        """Parse a single arXiv entry into a paper dictionary."""
        try:
            # Extract arXiv ID from URL
            arxiv_id = entry.id.split("/abs/")[-1]

            # Extract authors
            authors = [author.name for author in entry.authors]

            # Extract categories (primary and secondary)
            categories = list(set([tag.term for tag in entry.tags if hasattr(tag, "term")]))

            # Build URLs
            pdf_url = entry.link.replace("/abs/", "/pdf/") + ".pdf"

            # Parse published date - arXiv returns ISO 8601 format
            if isinstance(entry.published, str):
                published_date = datetime.fromisoformat(entry.published.replace("Z", "+00:00")).date()
            else:
                # feedparser may have already parsed it
                published_date = entry.published

            return {
                "arxiv_id": arxiv_id,
                "title": entry.title,
                "authors": json.dumps(authors),
                "abstract": entry.summary.strip(),
                "published_date": published_date,
                "pdf_url": pdf_url,
                "arxiv_url": entry.link,
                "categories": json.dumps(categories),
                "keywords": None,
            }

        except Exception as e:
            print(f"Error parsing entry: {e}")
            return None

    async def save_papers(
        self, db: AsyncSession, papers: List[Dict[str, Any]]
    ) -> int:
        """Save papers to database, skipping duplicates."""
        saved_count = 0

        for paper_data in papers:
            # Check if paper already exists
            result = await db.execute(
                select(Paper).where(Paper.arxiv_id == paper_data["arxiv_id"])
            )
            existing = result.scalar_one_or_none()

            if existing:
                continue

            # Create new paper
            paper = Paper(**paper_data)
            db.add(paper)
            saved_count += 1

        await db.commit()
        return saved_count

    async def get_papers_by_date(
        self,
        db: AsyncSession,
        paper_date: date,
        skip: int = 0,
        limit: int = 20,
        category: Optional[str] = None,
    ) -> tuple[List[Paper], int]:
        """Get papers for a specific date from database."""
        query = select(Paper).where(Paper.published_date == paper_date)

        if category:
            query = query.where(Paper.categories.contains(f'"{category}"'))

        # Get total count using the same query
        from sqlalchemy import select as select2
        count_query = select2(func.count(Paper.id)).where(Paper.published_date == paper_date)
        if category:
            count_query = count_query.where(Paper.categories.contains(f'"{category}"'))

        result = await db.execute(count_query)
        total = result.scalar() or 0

        # Get papers with pagination
        query = query.order_by(Paper.collected_at.desc()).offset(skip).limit(limit)
        result = await db.execute(query)
        papers = result.scalars().all()

        return list(papers), total

    async def get_latest_papers(
        self,
        db: AsyncSession,
        skip: int = 0,
        limit: int = 20,
        category: Optional[str] = None,
    ) -> tuple[List[Paper], int]:
        """Get the most recent papers from database."""
        query = select(Paper)

        if category:
            query = query.where(Paper.categories.contains(f'"{category}"'))

        # Get total count
        if category:
            count_query = select(func.count()).select_from(
                query.where(Paper.categories.contains(f'"{category}"'))
            )
        else:
            count_query = select(func.count()).select_from(Paper)

        result = await db.execute(count_query)
        total = result.scalar() or 0

        # Get papers with pagination
        query = query.order_by(Paper.published_date.desc()).offset(skip).limit(limit)
        result = await db.execute(query)
        papers = result.scalars().all()

        return list(papers), total

    async def get_available_dates(
        self, db: AsyncSession, limit: int = 30
    ) -> List[Dict[str, Any]]:
        """Get list of dates with available paper collections."""
        result = await db.execute(
            select(
                Paper.published_date,
                func.count(Paper.id).label("paper_count")
            )
            .group_by(Paper.published_date)
            .order_by(Paper.published_date.desc())
            .limit(limit)
        )

        dates = []
        for row in result:
            dates.append({
                "date": row.published_date,
                "paper_count": row.paper_count
            })

        return dates

    async def get_date_range(self, db: AsyncSession) -> Dict[str, Any]:
        """Get the earliest and latest available collection dates."""
        result = await db.execute(
            select(
                func.min(Paper.published_date).label("earliest"),
                func.max(Paper.published_date).label("latest")
            )
        )
        row = result.one()

        return {
            "earliest_date": row.earliest,
            "latest_date": row.latest
        }

    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()
