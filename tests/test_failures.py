import pytest
import httpx

def test_prtg_unreachable(client, mocker):
    # Mock httpx AsyncClient.get to raise ConnectError
    mock_get = mocker.patch("httpx.AsyncClient.get")
    mock_get.side_effect = httpx.ConnectError("Failed to connect to host")
    
    resp = client.get("/api/report/daily?device=paloalto&date=2026-06-12")
    assert resp.status_code == 500
    data = resp.json()
    assert "Failed to connect to host" in data["detail"]

def test_invalid_date_preset(client, mocker):
    resp = client.get("/api/report/monthly?device=coreswitch&month=2026-13")
    assert resp.status_code == 500

def test_job_history_when_db_error(client, mocker):
    mock_add = mocker.patch("sqlalchemy.orm.Session.add")
    mock_add.side_effect = Exception("database is locked")
    
    resp = client.post("/api/screenshot/start?device_key=paloalto&period=2026-06")
    assert resp.status_code == 500
