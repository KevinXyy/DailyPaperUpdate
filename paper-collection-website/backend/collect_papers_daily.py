"""
Simulate daily paper collection from arXiv.
This script collects papers and organizes them by their actual publication date.
"""
import asyncio
import sys
from datetime import date, datetime, timedelta
from app.services.arxiv_collector import ArXivCollector
from app.db import async_session_maker
from app.models.collection_log import CollectionLog
from collections import defaultdict


async def collect_papers_for_date(target_date: date):
    """Collect papers that were published on a specific date."""
    print(f"\n{'='*60}")
    print(f"Collecting papers published on: {target_date}")
    print(f"{'='*60}")

    collector = ArXivCollector()

    try:
        # Fetch papers from arXiv API
        import httpx
        import feedparser

        category_query = " OR ".join([f"cat:{cat}" for cat in collector.CATEGORIES.keys()])
        search_query = f"({category_query})"

        # Get a larger batch to ensure we get papers for the target date
        params = {
            "search_query": search_query,
            "start": 0,
            "max_results": 1000,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        }

        response = await collector.client.get(collector.BASE_URL, params=params)
        response.raise_for_status()

        feed = feedparser.parse(response.content)

        # Filter papers by target date and count by actual publication date
        papers_by_date = defaultdict(list)

        for entry in feed.entries:
            paper = collector._parse_arxiv_entry(entry)
            if paper:
                papers_by_date[paper["published_date"]].append(paper)

        # Get papers for the target date
        target_papers = papers_by_date.get(target_date, [])

        print(f"\nFound {len(target_papers)} papers published on {target_date}")

        if len(target_papers) == 0:
            print("No new papers found for this date.")

            # Log this
            async with async_session_maker() as db:
                log = CollectionLog(
                    collection_date=target_date,
                    status="no_papers",
                    papers_collected=0,
                    completed_at=datetime.now()
                )
                db.add(log)
                await db.commit()
            return 0

        # Show sample
        print("\nSample papers:")
        for i, paper in enumerate(target_papers[:5], 1):
            print(f"  {i}. {paper['title'][:80]}...")
        if len(target_papers) > 5:
            print(f"  ... and {len(target_papers) - 5} more")

        # Save to database
        async with async_session_maker() as db:
            saved_count = await collector.save_papers(db, target_papers)

            # Log the collection
            log = CollectionLog(
                collection_date=target_date,
                status="success",
                papers_collected=saved_count,
                completed_at=datetime.now()
            )
            db.add(log)
            await db.commit()

            print(f"\n✓ Saved {saved_count} papers to database")

            # Also create logs for any other dates we found
            for pub_date, papers in papers_by_date.items():
                if pub_date != target_date and len(papers) > 0:
                    log = CollectionLog(
                        collection_date=pub_date,
                        status="success",
                        papers_collected=len(papers),
                        completed_at=datetime.now()
                    )
                    db.add(log)
            await db.commit()

            print(f"  (Also indexed {len(papers_by_date) - 1} additional date(s))")

        return saved_count

    except Exception as e:
        print(f"\n✗ Error: {e}")

        # Log failure
        async with async_session_maker() as db:
            log = CollectionLog(
                collection_date=target_date,
                status="failed",
                papers_collected=0,
                error_message=str(e)
            )
            db.add(log)
            await db.commit()
        return 0

    finally:
        await collector.close()


async def collect_recent_papers(days: int = 7):
    """Collect papers from the last N days."""
    today = date.today()

    print(f"Collecting papers from the last {days} days...")

    total_collected = 0
    dates_with_papers = []

    for i in range(days):
        target_date = today - timedelta(days=i)
        count = await collect_papers_for_date(target_date)
        if count > 0:
            dates_with_papers.append(target_date)
            total_collected += count

    print(f"\n{'='*60}")
    print(f"Collection Summary")
    print(f"{'='*60}")
    print(f"Total papers collected: {total_collected}")
    print(f"Dates with papers: {len(dates_with_papers)}")
    for d in dates_with_papers:
        print(f"  - {d}")


async def main():
    """Main entry point."""
    if len(sys.argv) > 1:
        # Parse specific date
        try:
            target_date = datetime.strptime(sys.argv[1], "%Y-%m-%d").date()
            await collect_papers_for_date(target_date)
        except ValueError:
            print(f"Invalid date format: {sys.argv[1]}")
            print("Use format: YYYY-MM-DD (e.g., 2026-01-05)")
            sys.exit(1)
    else:
        # Collect papers from the last 7 days
        await collect_recent_papers(7)


if __name__ == "__main__":
    asyncio.run(main())
