import httpx
from bs4 import BeautifulSoup
import re
from datetime import datetime
from app.core.config import settings

def parse_dt(s):
    if not s: return None
    for sep in [" \u2212 ", " - "]:
        if sep in s:
            s = s.split(sep)[0].strip()
            break
    for fmt in ["%m/%d/%Y %I:%M:%S %p", "%m/%d/%Y %H:%M:%S", "%d.%m.%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S"]:
        try: return datetime.strptime(s, fmt)
        except ValueError: pass
    return None

def parse_num(v):
    m = re.search(r"([\d.]+)", str(v)) if v and str(v).strip() not in ("-", "", "No data") else None
    return float(m.group(1)) if m else None

def parse_prtg_table(html: str):
    soup = BeautifulSoup(html, "html.parser")
    table = next((t for t in soup.find_all("table") if t.find("th")), None)
    if not table: return [], []
    headers = [th.get_text(" ", strip=True) for th in table.find_all("th")]
    rows = []
    for tr in table.find_all("tr"):
        cells = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
        if cells:
            rows.append(dict(zip(headers, cells)))
    return headers, rows

class PRTGClient:
    def __init__(self):
        self.base_url = settings.PRTG_HOST.rstrip('/')
        self.auth_params = {
            "username": settings.PRTG_USERNAME,
            "passhash": settings.PRTG_PASSHASH
        }
        self.verify_ssl = settings.PRTG_VERIFY_SSL

    async def get_historic_data(self, sensor_id: str, sdate: str, edate: str, avg: int = 3600):
        params = {
            "id": sensor_id,
            "sdate": sdate,
            "edate": edate,
            "avg": avg,
            "pctavg": 300,
            "pctshow": "false",
            "pct": 95,
            "pctmode": "false",
            **self.auth_params
        }
        async with httpx.AsyncClient(verify=self.verify_ssl, timeout=60.0) as client:
            resp = await client.get(f"{self.base_url}/historicdata_html.htm", params=params)
            resp.raise_for_status()
            headers, rows = parse_prtg_table(resp.text)
            return headers, rows

    async def check_connection(self):
        async with httpx.AsyncClient(verify=self.verify_ssl, timeout=15.0) as client:
            resp = await client.get(
                f"{self.base_url}/api/status.json", 
                params=self.auth_params
            )
            return resp.status_code == 200
