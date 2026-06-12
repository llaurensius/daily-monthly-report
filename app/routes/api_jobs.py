import uuid
from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.job import JobHistory
from app.schemas.job import JobHistoryResponse
from app.services.screenshot_svc import run_screenshot_job
from app.core.devices import get_device_by_key, get_all_switch_tors
from fastapi.responses import FileResponse
from app.core.config import settings

router = APIRouter()

@router.post("/screenshot/start", response_model=JobHistoryResponse)
async def start_screenshot_job(
    device_key: str, 
    period: str, 
    full_month: bool = False, 
    bg_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    job_id = uuid.uuid4().hex
    
    # Generate URLs
    items = []
    if len(period) == 7:
        # Monthly Logic
        import calendar
        y, m = map(int, period.split("-"))
        n_days = calendar.monthrange(y, m)[1]
        dates = [f"{y}-{m:02d}-{d:02d}" for d in range(1, n_days + 1)]
        sfx = "&avg=3600&pctavg=300&pctshow=false&pct=95&pctmode=false"
        
        if device_key == "switchtor":
            for date in dates:
                sdate = f"{date}-00-00-00"
                edate = f"{date}-23-59-00"
                for sw in get_all_switch_tors():
                    items.append({
                        "url": f"/historicdata_html.htm?id={sw['id']}&sdate={sdate}&edate={edate}{sfx}",
                        "filename": f"{sw['name'].replace(' ', '_')}_{date}.png"
                    })
        else:
            dev = get_device_by_key(device_key)
            if dev and "sensors" in dev:
                for date in dates:
                    sdate = f"{date}-00-00-00"
                    edate = f"{date}-23-59-00"
                    for sensor in dev["sensors"]:
                        items.append({
                            "url": f"/historicdata_html.htm?id={sensor['id']}&sdate={sdate}&edate={edate}{sfx}",
                            "filename": f"{dev['name'].replace(' ', '_')}_{sensor['name'].replace(' ', '_')}_{date}.png"
                        })
            else:
                raise HTTPException(status_code=400, detail="Unknown device or no sensors configured")
    else:
        # Daily Logic (All Devices at once)
        if device_key == "all_daily":
            # Urutan sesuai old daily-report
            ordered_devices = [
                ("01_Core_Router", "5515"),
                ("02_Firewall_Palo_Alto", "3232"),
                ("03_Firewall_Checkpoint", "7722"),
                ("04_Switch_Core", "2955"),
                ("05_Switch_ToR_Colocation_Kab_Kota_1", "2773"),
                ("06_Switch_ToT_Colocation_Kab_Kota_2", "2777"),
                ("07_Switch_ToR_Colocation_Kab_Kota_3", "4565"),
                ("08_Switch_ToR_Rack_8", "8070"),
                ("09_Switch_ToR_Rack_9", "8074"),
                ("10_Switch_ToR_Rack_10", "2795"),
                ("11_Switch_ToR_Rack_11", "2798"),
                ("12_Switch_ToR_Rack_12", "2800"),
                ("13_Switch_ToR_Rack_15", "8076"),
                ("14_Switch_ToR_Rack_16", "8078")
            ]
            for prefix, dev_id in ordered_devices:
                items.append({
                    "url": f"/device.htm?id={dev_id}&tabid=1&contentonly=1",
                    "filename": f"{prefix}_{period}.png"
                })
        elif device_key == "switchtor":
            for sw in get_all_switch_tors():
                items.append({
                    "url": f"/device.htm?id={sw['device_id']}&tabid=1&contentonly=1",
                    "filename": f"{sw['name'].replace(' ', '_')}_{period}.png"
                })
        else:
            dev = get_device_by_key(device_key)
            if dev:
                items.append({
                    "url": f"/device.htm?id={dev['id']}&tabid=1&contentonly=1",
                    "filename": f"{dev['name'].replace(' ', '_')}_{period}.png"
                })
            else:
                raise HTTPException(status_code=400, detail="Unknown device")

    if not items:
        raise HTTPException(status_code=400, detail="No URLs to screenshot")
        
    zip_filename = f"prtg_{device_key}_{period}.zip"
    
    new_job = JobHistory(
        id=job_id,
        type="screenshot",
        target_device=device_key,
        status="queued"
    )
    try:
        db.add(new_job)
        db.commit()
        db.refresh(new_job)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    
    bg_tasks.add_task(run_screenshot_job, job_id, items, zip_filename)
    return new_job

@router.get("/jobs", response_model=list[JobHistoryResponse])
def get_jobs(db: Session = Depends(get_db)):
    return db.query(JobHistory).order_by(JobHistory.requested_at.desc()).limit(50).all()

@router.get("/screenshot/download")
def download_screenshot(job_id: str, db: Session = Depends(get_db)):
    job = db.query(JobHistory).filter(JobHistory.id == job_id).first()
    if not job or job.status != "success" or not job.output_filename:
        raise HTTPException(status_code=404, detail="File not ready or job failed")
    
    zip_path = settings.DOWNLOADS_DIR / job.output_filename
    if not zip_path.exists():
        raise HTTPException(status_code=404, detail="File not found on server")
        
    return FileResponse(
        path=str(zip_path),
        media_type="application/zip",
        filename=job.output_filename,
        headers={"Cache-Control": "no-store"}
    )

@router.delete("/jobs/clear")
def clear_all_jobs(db: Session = Depends(get_db)):
    import shutil
    try:
        # Clear database
        db.query(JobHistory).delete()
        db.commit()
        
        # Clear downloads directory
        if settings.DOWNLOADS_DIR.exists():
            for f in settings.DOWNLOADS_DIR.iterdir():
                if f.is_file():
                    f.unlink()
                    
        # Clear screenshots directory
        if settings.SCREENSHOTS_DIR.exists():
            for d in settings.SCREENSHOTS_DIR.iterdir():
                if d.is_dir():
                    shutil.rmtree(d)
                elif d.is_file():
                    d.unlink()
                    
        return {"detail": "History and files cleared successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
