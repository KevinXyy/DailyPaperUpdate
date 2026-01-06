from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import date, datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.services.arxiv_collector import ArXivCollector
from app.models.collection_log import CollectionLog
from app.db import async_session_maker
from app.config import settings


class PaperScheduler:
    """Scheduler for daily paper collection."""

    def __init__(self):
        self.scheduler = AsyncIOScheduler(timezone=settings.scheduler_timezone)
        self.collector = ArXivCollector()

    async def daily_collection_job(self):
        """Background job to collect daily papers."""
        target_date = date.today()

        print(f"Starting paper collection for {target_date}")

        async with async_session_maker() as db:
            try:
                # Fetch papers from arXiv
                papers = await self.collector.fetch_papers_by_date(target_date)

                # Save to database
                saved_count = await self.collector.save_papers(db, papers)

                # Log the collection
                log = CollectionLog(
                    collection_date=target_date,
                    status="success" if saved_count > 0 else "no_papers",
                    papers_collected=saved_count,
                    completed_at=datetime.now()
                )
                db.add(log)
                await db.commit()

                print(f"Successfully collected {saved_count} papers for {target_date}")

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

                print(f"Failed to collect papers for {target_date}: {e}")

    def start(self):
        """Start the scheduler."""
        if not settings.scheduler_enabled:
            print("Scheduler is disabled in settings")
            return

        # Schedule daily job at 2 AM UTC
        self.scheduler.add_job(
            self.daily_collection_job,
            trigger=CronTrigger(hour=2, minute=0),
            id="daily_paper_collection",
            replace_existing=True
        )

        self.scheduler.start()
        print("Scheduler started - next run at 2 AM UTC daily")

    def shutdown(self):
        """Shutdown the scheduler."""
        self.scheduler.shutdown()
        import asyncio
        asyncio.create_task(self.collector.close())


# Global scheduler instance
scheduler = PaperScheduler()
