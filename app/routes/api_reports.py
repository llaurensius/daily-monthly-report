from fastapi import APIRouter, HTTPException
from app.services.report_svc import ReportService

router = APIRouter()
report_service = ReportService()

@router.get("/report/daily")
async def get_daily_report(device: str, date: str):
    # date format: YYYY-MM-DD
    if not device or not date:
        raise HTTPException(status_code=400, detail="Missing parameters")
    try:
        sdate = f"{date}-00-00-00"
        edate = f"{date}-23-59-00"
        if device == "switchtor":
            y, m, d = map(int, date.split("-"))
            rows = await report_service.fetch_switchtor_daily(sdate, edate, y, m, d)
        else:
            rows = await report_service.fetch_device_sensor_data(device, sdate, edate, avg=3600)
        return {"success": True, "data": rows, "device": device, "date": date}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/report/monthly")
async def get_monthly_report(device: str, month: str):
    # month format: YYYY-MM
    if not device or not month:
        raise HTTPException(status_code=400, detail="Missing parameters")
    try:
        y, m = map(int, month.split("-"))
        ny, nm = (y+1, 1) if m == 12 else (y, m+1)
        sdate = f"{y}-{m:02d}-01-00-00-00"
        edate = f"{ny}-{nm:02d}-01-00-00-00"
        if device == "switchtor":
            rows = await report_service.fetch_switchtor_monthly(sdate, edate, y, m)
        else:
            rows = await report_service.fetch_device_sensor_data(device, sdate, edate, avg=86400)
        return {"success": True, "data": rows, "device": device, "month": month}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
