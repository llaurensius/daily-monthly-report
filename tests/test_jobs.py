import pytest

def test_start_screenshot_job_and_history(client, mocker):
    # Mock the actual playwright background job to prevent it from running
    mock_run = mocker.patch("app.routes.api_jobs.run_screenshot_job")
    
    # Trigger Job
    resp = client.post("/api/screenshot/start?device_key=paloalto&period=2026-06")
    assert resp.status_code == 200
    data = resp.json()
    assert "id" in data
    assert data["target_device"] == "paloalto"
    assert data["status"] == "queued"
    
    job_id = data["id"]
    mock_run.assert_called_once()
    
    # Check Job History API
    resp_hist = client.get("/api/jobs")
    assert resp_hist.status_code == 200
    jobs = resp_hist.json()
    assert isinstance(jobs, list)
    assert any(j["id"] == job_id for j in jobs)

def test_start_screenshot_invalid_device(client):
    resp = client.post("/api/screenshot/start?device_key=unknown_device&period=2026-06")
    assert resp.status_code == 400
    assert "Unknown device" in resp.json()["detail"]

def test_download_not_ready(client):
    resp = client.get("/api/screenshot/download?job_id=fake_id")
    assert resp.status_code == 404
    assert "not ready" in resp.json()["detail"] or "not found" in resp.json()["detail"]
