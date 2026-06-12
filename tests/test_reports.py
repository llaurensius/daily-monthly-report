import pytest

def test_daily_report_api(client, mocker):
    # Mock fetch_device_sensor_data from ReportService
    mock_fetch = mocker.patch("app.services.report_svc.ReportService.fetch_device_sensor_data")
    mock_fetch.return_value = [{"time": "2026-06-12 12:00", "cpu": 15.0}]
    
    resp = client.get("/api/report/daily?device=paloalto&date=2026-06-12")
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert data["device"] == "paloalto"
    assert len(data["data"]) == 1
    assert data["data"][0]["cpu"] == 15.0

def test_monthly_report_api(client, mocker):
    mock_fetch = mocker.patch("app.services.report_svc.ReportService.fetch_device_sensor_data")
    mock_fetch.return_value = [{"date": "2026-06-01", "uptime": 100.0}]
    
    resp = client.get("/api/report/monthly?device=coreswitch&month=2026-06")
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert data["device"] == "coreswitch"
    assert data["data"][0]["uptime"] == 100.0

def test_report_api_missing_params(client):
    resp = client.get("/api/report/daily?device=paloalto")
    # FastAPI does not automatically handle this cleanly since we define parameters as normal rather than Query, 
    # wait, we didn't specify them as Query, so missing params usually raise 422 Unprocessable Entity.
    assert resp.status_code == 422
