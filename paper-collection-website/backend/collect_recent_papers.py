"""
Simple script to fetch recent papers from arXiv and save them.
"""
import asyncio
from app.services.arxiv_collector import ArXivCollector
from app.db import async_session_maker
from datetime import datetime


async def collect_recent_papers():
    """Fetch recent papers and save to database."""
    print("Fetching recent papers from arXiv...")

    collector = ArXivCollector()

    try:
        # Fetch papers directly from arXiv API
        import httpx
        import feedparser
        import json

        category_query = " OR ".join([f"cat:{cat}" for cat in collector.CATEGORIES.keys()])
        search_query = f"({category_query})"

        params = {
            "search_query": search_query,
            "start": 0,
            "max_results": 100,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        }

        response = await collector.client.get(collector.BASE_URL, params=params)
        response.raise_for_status()

        feed = feedparser.parse(response.content)

        papers = []
        for entry in feed.entries:
            paper = collector._parse_arxiv_entry(entry)
            if paper:
                papers.append(paper)

        print(f"Fetched {len(papers)} papers")

        # Save to database
        async with async_session_maker() as db:
            saved_count = await collector.save_papers(db, papers)

            # Log the collection
            from app.models.collection_log import CollectionLog
            log = CollectionLog(
                collection_date=datetime.now().date(),
                status="success",
                papers_collected=saved_count,
                completed_at=datetime.now()
            )
            db.add(log)
            await db.commit()

            print(f"Successfully saved {saved_count} papers to database")

            # Show sample
            if saved_count > 0:
                print("\nSample papers:")
                for i, paper in enumerate(papers[:5], 1):
                    print(f"  {i}. {paper['title'][:80]}...")
                if saved_count > 5:
                    print(f"  ... and {saved_count - 5} more")

    finally:
        await collector.close()


if __name__ == "__main__":
    asyncio.run(collect_recent_papers())
