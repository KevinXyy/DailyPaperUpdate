"""
Script to fetch recent papers from arXiv and save them with their actual publication dates.
"""
import asyncio
from app.services.arxiv_collector import ArXivCollector
from app.db import async_session_maker
from app.models.collection_log import CollectionLog
from datetime import datetime
from collections import defaultdict


async def collect_and_organize_papers():
    """Fetch recent papers and organize them by their actual publication date."""
    print("Fetching recent papers from arXiv...")

    collector = ArXivCollector()

    try:
        # Fetch papers directly from arXiv API
        import httpx
        import feedparser
        import json

        category_query = " OR ".join([f"cat:{cat}" for cat in collector.CATEGORIES.keys()])
        search_query = f"({category_query})"

        # Get more papers to have a better chance of different dates
        params = {
            "search_query": search_query,
            "start": 0,
            "max_results": 500,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        }

        response = await collector.client.get(collector.BASE_URL, params=params)
        response.raise_for_status()

        feed = feedparser.parse(response.content)

        # Group papers by publication date
        papers_by_date = defaultdict(list)
        all_papers = []

        for entry in feed.entries:
            paper = collector._parse_arxiv_entry(entry)
            if paper:
                all_papers.append(paper)
                papers_by_date[paper["published_date"]].append(paper)

        print(f"Fetched {len(all_papers)} papers")
        print(f"Found papers on {len(papers_by_date)} different dates:")

        # Show date distribution
        for pub_date, papers in sorted(papers_by_date.items(), reverse=True):
            print(f"  {pub_date}: {len(papers)} papers")

        # Save all papers to database
        async with async_session_maker() as db:
            saved_count = await collector.save_papers(db, all_papers)

            # Create log entries for each date
            for pub_date, papers in sorted(papers_by_date.items(), reverse=True):
                log = CollectionLog(
                    collection_date=pub_date,
                    status="success",
                    papers_collected=len(papers),
                    completed_at=datetime.now()
                )
                db.add(log)

            await db.commit()

            print(f"\nSuccessfully saved {saved_count} papers to database")

            # Show sample from each date
            if saved_count > 0:
                print("\nPapers by publication date:")
                for pub_date, papers in sorted(papers_by_date.items(), reverse=True):
                    print(f"\n{pub_date} ({len(papers)} papers):")
                    for i, paper in enumerate(papers[:2], 1):
                        print(f"  {i}. {paper['title'][:70]}...")
                    if len(papers) > 2:
                        print(f"  ... and {len(papers) - 2} more")

    finally:
        await collector.close()


if __name__ == "__main__":
    asyncio.run(collect_and_organize_papers())
