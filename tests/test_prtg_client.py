import pytest
import datetime
from app.services.prtg_client import parse_dt, parse_num, parse_prtg_table, PRTGClient

def test_parse_dt():
    assert parse_dt("06/12/2026 12:00:00 AM") == datetime.datetime(2026, 6, 12, 0, 0)
    assert parse_dt("12.06.2026 14:30:00") == datetime.datetime(2026, 6, 12, 14, 30)
    assert parse_dt("2026-06-12 15:45:00 - 2026-06-12 16:45:00") == datetime.datetime(2026, 6, 12, 15, 45)
    assert parse_dt("-") is None

def test_parse_num():
    assert parse_num("98.5 %") == 98.5
    assert parse_num("100 msec") == 100.0
    assert parse_num("< 1") == 1.0
    assert parse_num("-") is None
    assert parse_num("No data") is None

def test_parse_prtg_table():
    html = """
    <html>
      <body>
        <table>
          <tr><th>Date</th><th>CPU Load</th></tr>
          <tr><td>06/12/2026 12:00:00 AM</td><td>15.5 %</td></tr>
          <tr><td>06/12/2026 01:00:00 AM</td><td>20.0 %</td></tr>
        </table>
      </body>
    </html>
    """
    headers, rows = parse_prtg_table(html)
    assert headers == ["Date", "CPU Load"]
    assert len(rows) == 2
    assert rows[0]["Date"] == "06/12/2026 12:00:00 AM"
    assert rows[0]["CPU Load"] == "15.5 %"

@pytest.mark.asyncio
async def test_get_historic_data(httpx_mock):
    html_response = "<table><tr><th>Date</th><th>Sensor</th></tr><tr><td>1</td><td>2</td></tr></table>"
    httpx_mock.add_response(text=html_response)
    
    client = PRTGClient()
    headers, rows = await client.get_historic_data("1234", "2026-06-01-00-00-00", "2026-06-02-00-00-00")
    
    assert headers == ["Date", "Sensor"]
    assert rows == [{"Date": "1", "Sensor": "2"}]
