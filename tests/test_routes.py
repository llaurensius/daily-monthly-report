def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_dashboard_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Dashboard" in response.text
    assert "PRTG App" in response.text

def test_screenshot_page(client):
    response = client.get("/screenshot")
    assert response.status_code == 200
    assert "Run Screenshot Job" in response.text

def test_report_pages(client):
    assert client.get("/report/daily").status_code == 200
    assert client.get("/report/monthly").status_code == 200
    assert client.get("/history").status_code == 200
    assert client.get("/settings").status_code == 200
