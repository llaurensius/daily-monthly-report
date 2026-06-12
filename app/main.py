from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.db.database import Base, engine
from app.core.config import settings
from app.routes import api_jobs, api_reports
from app.services.cleanup_svc import cleanup_old_files
import asyncio
import logging

logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

def cleanup_zombie_jobs():
    from app.models.job import JobHistory
    from app.db.database import SessionLocal
    db = SessionLocal()
    try:
        zombies = db.query(JobHistory).filter(JobHistory.status == "running").all()
        for z in zombies:
            z.status = "failed"
            z.error_message = "Job dihentikan paksa (Server Restart)"
        db.commit()
    finally:
        db.close()

cleanup_zombie_jobs()

# Ensure temp directories exist
settings.DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
settings.SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="PRTG Unified Dashboard")

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/health")
def health_check():
    return {"status": "ok"}

from app.routes import api_jobs, api_reports, pages

app.include_router(pages.router)
app.include_router(api_jobs.router, prefix="/api")
app.include_router(api_reports.router, prefix="/api")

async def periodic_cleanup():
    while True:
        try:
            cleanup_old_files()
        except Exception as e:
            logger.error(f"Cleanup error: {e}")
        await asyncio.sleep(3600)  # Run every hour

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(periodic_cleanup())

