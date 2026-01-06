"""
Manual script to collect papers from arXiv for a specific date.
Run this with: python collect_papers.py [date]

Example:
  python collect_papers.py              # Collect today's papers
  python collect_papers.py 2024-01-15   # Collect papers for specific date
"""

import asyncio
import sys
from datetime import date, datetime
from app.services.arxiv_collector import ArXivCollector
from app.db import async_session_maker
from app.models.collection_log import CollectionLog


async def collect_papers(target_date: date = None):
    """Collect papers for the specified date."""
    if target_date is None:
        target_date = date.today()

    print(f"Starting paper collection for {target_date}")

    collector = ArXivCollector()

    async with async_session_maker() as db:
        try:
            # Fetch papers from arXiv
            print(f"Fetching papers from arXiv...")
            papers = await collector.fetch_papers_by_date(target_date)

            print(f"Found {len(papers)} papers for {target_date}")

            # Save to database
            print("Saving papers to database...")
            saved_count = await collector.save_papers(db, papers)

            # Log the collection
            log = CollectionLog(
                collection_date=target_date,
                status="success" if saved_count > 0 else "no_papers",
                papers_collected=saved_count,
                completed_at=datetime.now()
            )
            db.add(log)
            await db.commit()

            print(f"\nSuccessfully collected {saved_count} papers for {target_date}")

            # Show sample of papers
            if saved_count > 0:
                print("\nSample papers:")
                for i, paper in enumerate(papers[:5], 1):
                    print(f"  {i}. {paper['title'][:80]}...")
                if saved_count > 5:
                    print(f"  ... and {saved_count - 5} more")

        except Exception as e:
            # Log failure
            log = CollectionLog(
                collection_date=target_date,
                status="failed",
                papers_collected=0,
                error_message=str(e)
            )
            db.add(log)
            await db.commit()

            print(f"\nFailed to collect papers for {target_date}: {e}")
            raise

    await collector.close()


def main():
    """Main entry point."""
    target_date = None

    # Parse command line arguments
    if len(sys.argv) > 1:
        try:
            target_date = datetime.strptime(sys.argv[1], "%Y-%m-%d").date()
        except ValueError:
            print(f"Invalid date format: {sys.argv[1]}")
            print("Use format: YYYY-MM-DD (e.g., 2024-01-15)")
            sys.exit(1)

    # Run the collection
    asyncio.run(collect_papers(target_date))


if __name__ == "__main__":
    main()
