import asyncio
import zipfile
import shutil
from pathlib import Path
from datetime import datetime
from playwright.async_api import async_playwright
from app.core.config import settings
from app.db.database import SessionLocal
from app.models.job import JobHistory
from app.core.devices import load_devices

PRTG_LOGIN_URL = f"{settings.PRTG_HOST.rstrip('/')}/index.htm"

async def update_job_status(job_id: str, status: str, message: str = None, zip_filename: str = None):
    db = SessionLocal()
    try:
        job = db.query(JobHistory).filter(JobHistory.id == job_id).first()
        if job:
            job.status = status
            if status == "running" and job.started_at is None:
                job.started_at = datetime.utcnow()
            if status in ["success", "failed"]:
                job.finished_at = datetime.utcnow()
            if message:
                job.error_message = message
            if zip_filename:
                job.output_filename = zip_filename
            db.commit()
    finally:
        db.close()

async def run_screenshot_job(job_id: str, items: list, zip_filename: str):
    await update_job_status(job_id, "running")
    
    tmp_dir = settings.SCREENSHOTS_DIR / job_id
    tmp_dir.mkdir(parents=True, exist_ok=True)
    zip_path = settings.DOWNLOADS_DIR / zip_filename
    
    try:
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(
                headless=True,
                args=["--no-sandbox", "--disable-dev-shm-usage"]
            )
            context = await browser.new_context(
                ignore_https_errors=True,
                viewport={"width": 1920, "height": 1080}
            )
            
            # Login First
            page = await context.new_page()
            await page.goto(PRTG_LOGIN_URL, wait_until="load", timeout=60000)
            await page.fill("input[name='username']", settings.PRTG_USERNAME)
            await page.fill("input[name='password']", settings.PRTG_PASSWORD)
            # Jangan tunggu navigasi dari click secara implisit, paksa click dan tunggu manual
            await page.click("input[type='submit']", force=True)
            await asyncio.sleep(3) # Let login processing & cookies settle
            await page.close()
            
            # Concurrency Control (Dipercepat dari 3 menjadi 15)
            sem = asyncio.Semaphore(15)
            
            total_items = len(items)
            completed = 0
            
            async def take_screenshot(item):
                nonlocal completed
                async with sem:
                    spage = await context.new_page()
                    try:
                        url = f"{settings.PRTG_HOST.rstrip('/')}{item['url']}"
                        await spage.goto(url, wait_until="load", timeout=60000)
                        await asyncio.sleep(4) # Extra delay for AJAX charts to fully render
                        await spage.screenshot(
                            path=str(tmp_dir / item["filename"]),
                            full_page=True
                        )
                    except Exception as e:
                        print(f"Error screenshotting {item['filename']}: {e}")
                    finally:
                        await spage.close()
                
                completed += 1
                if completed % 5 == 0 or completed == total_items:
                    await update_job_status(job_id, "running", message=f"Progress: {completed} / {total_items} screenshots")

            # Execute all
            await asyncio.gather(*(take_screenshot(i) for i in items))
            
            await context.close()
            await browser.close()
            
        # Zip files
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in sorted(tmp_dir.iterdir()):
                zf.write(f, f.name)
                
        await update_job_status(job_id, "success", zip_filename=zip_filename)
        
    except Exception as e:
        await update_job_status(job_id, "failed", message=str(e))
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
