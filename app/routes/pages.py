from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from app.core.config import settings

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/")
def dashboard(request: Request):
    return templates.TemplateResponse(request=request, name="dashboard.html", context={"title": "Dashboard"})

@router.get("/screenshot")
def screenshot(request: Request):
    return templates.TemplateResponse(request=request, name="screenshot.html", context={"title": "Screenshot Automation"})

@router.get("/report/daily")
def report_daily(request: Request):
    return templates.TemplateResponse(request=request, name="report_daily.html", context={"title": "Daily Report"})

@router.get("/report/monthly")
def report_monthly(request: Request):
    return templates.TemplateResponse(request=request, name="report_monthly.html", context={"title": "Monthly Report"})

@router.get("/history")
def history(request: Request):
    return templates.TemplateResponse(request=request, name="history.html", context={"title": "Job History"})

@router.get("/settings")
def get_settings(request: Request):
    config_info = {
        "prtg_host": settings.PRTG_HOST,
        "prtg_username": settings.PRTG_USERNAME,
        "verify_ssl": settings.PRTG_VERIFY_SSL,
        "retention_minutes": settings.FILE_RETENTION_MINUTES
    }
    return templates.TemplateResponse(request=request, name="settings.html", context={"title": "Settings", "config": config_info})
