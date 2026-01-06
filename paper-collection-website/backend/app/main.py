from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api import papers, dates
from app.db import engine, Base
from app.services.scheduler import scheduler


# Create FastAPI app
app = FastAPI(
    title="Paper Collection API",
    description="API for collecting and browsing AI/3DCG papers from arXiv",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(papers.router)
app.include_router(dates.router)


@app.on_event("startup")
async def startup_event():
    """Initialize database and start scheduler."""
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    print("Database tables created")

    # Start scheduler
    scheduler.start()


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    scheduler.shutdown()
    await engine.dispose()
    print("Shutdown complete")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Paper Collection API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
