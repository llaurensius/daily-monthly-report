import asyncio
from typing import Optional
from app.services.prtg_client import PRTGClient, parse_dt, parse_num
from app.core.devices import get_device_by_key, get_all_switch_tors

def seconds_to_hms(sec):
    if sec is None: return None
    sec = int(sec)
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}h {m}m {s}s"

def find_col(headers, *kw):
    for h in headers:
        if all(k in h.lower() for k in kw): return h
    return None

class ReportService:
    def __init__(self):
        self.client = PRTGClient()

    async def fetch_device_sensor_data(self, device_key: str, sdate: str, edate: str, avg: int = 3600):
        device_cfg = get_device_by_key(device_key)
        if not device_cfg:
            raise ValueError(f"Device {device_key} not found")
        
        sensors = device_cfg.get("sensors", [])
        data = {s["key"]: {} for s in sensors}
        
        # Gather concurrently
        tasks = []
        for s in sensors:
            tasks.append(self._fetch_and_parse_sensor(s, sdate, edate, avg))
            
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        exceptions = [res for res in results if isinstance(res, Exception)]
        if len(exceptions) == len(sensors) and len(sensors) > 0:
            raise exceptions[0] # Bubble up the first error if all failed (e.g. host unreachable)
            
        for i, s in enumerate(sensors):
            res = results[i]
            if isinstance(res, Exception):
                print(f"[ERROR] Fetching sensor {s['key']}: {res}")
            else:
                data[s["key"]] = res
        
        return self._merge_rows(data, sensors, avg)

    async def _fetch_and_parse_sensor(self, sensor, sdate, edate, avg):
        headers, rows = await self.client.get_historic_data(sensor["id"], sdate, edate, avg)
        dt_col = find_col(headers, "date") or find_col(headers, "time") or (headers[0] if headers else None)
        val_col = find_col(headers, sensor["col"])
        
        result = {}
        if not dt_col or not val_col: return result
        
        for row in rows:
            dt = parse_dt(row.get(dt_col, ""))
            if not dt: continue
            key = dt.strftime("%Y-%m-%d") if avg == 86400 else dt.strftime("%Y-%m-%d %H:%M")
            raw = row.get(val_col, "")
            
            if sensor.get("unit") in ("d", "text"):
                val = raw.strip() if raw and raw.strip() not in ("-", "", "No data") else None
            else:
                val = parse_num(raw)
                # handle special formula logic
                if val is not None and sensor.get("key") == "memory" and sensor.get("unit") == "%":
                    # For PA/CP where memory is inverted
                    if "percent available" in val_col.lower() and val <= 100:
                        val = round(100 - val, 2)
            if val is not None:
                result[key] = val
        return result

    def _merge_rows(self, sensor_data, sensors, avg):
        all_keys = set()
        for d in sensor_data.values():
            all_keys.update(d.keys())
        
        rows = []
        for k in sorted(all_keys):
            row = {"time" if avg < 86400 else "date": k}
            for s in sensors:
                row[s["key"]] = sensor_data.get(s["key"], {}).get(k)
            rows.append(row)
        return rows

    async def fetch_switchtor_daily(self, sdate: str, edate: str, year: int, month: int, day: int):
        switches = get_all_switch_tors()
        
        async def fetch_sw(sw):
            hdrs, rows = await self.client.get_historic_data(sw["id"], sdate, edate, 3600)
            dt_col = find_col(hdrs, "date") or find_col(hdrs, "time") or (hdrs[0] if hdrs else None)
            c_ping = find_col(hdrs, "ping time")
            c_down = find_col(hdrs, "downtime")
            c_cov  = find_col(hdrs, "coverage")
            c_pl   = find_col(hdrs, "packet loss")
            
            ping_v, down_v, cov_v, pl_v = [], [], [], []
            for row in rows:
                dt = parse_dt(row.get(dt_col, ""))
                if not dt: continue
                if (dt.year, dt.month, dt.day) != (year, month, day): continue
                
                for c, lst in [(c_ping, ping_v), (c_down, down_v), (c_cov, cov_v), (c_pl, pl_v)]:
                    v = parse_num(row.get(c, "")) if c else None
                    if v is not None: lst.append(v)
                    
            return {
                "name": sw["name"],
                "uptime": seconds_to_hms(sum(v/100*3600 for v in cov_v)) if cov_v else None,
                "uptime_pct": round(sum(cov_v)/len(cov_v), 1) if cov_v else None,
                "downtime": seconds_to_hms(sum(v/100*3600 for v in down_v)) if down_v else None,
                "downtime_pct": round(sum(down_v)/len(down_v), 1) if down_v else None,
                "ping": round(sum(ping_v)/len(ping_v), 2) if ping_v else None,
                "packetloss": round(sum(pl_v)/len(pl_v), 1) if pl_v else None
            }

        tasks = [fetch_sw(sw) for sw in switches]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        final_rows = []
        for i, res in enumerate(results):
            if isinstance(res, Exception):
                sw = switches[i]
                final_rows.append({
                    "name": sw["name"], "uptime": None, "uptime_pct": None, 
                    "downtime": None, "downtime_pct": None, "ping": None, "packetloss": None
                })
            else:
                final_rows.append(res)
        return final_rows

    async def fetch_switchtor_monthly(self, sdate: str, edate: str, year: int, month: int):
        switches = get_all_switch_tors()
        
        async def fetch_sw_detail(sw):
            hdrs, rows = await self.client.get_historic_data(sw["id"], sdate, edate, 86400)
            dt_col = find_col(hdrs, "date") or find_col(hdrs, "time") or (hdrs[0] if hdrs else None)
            c_ping = find_col(hdrs, "ping time")
            c_down = find_col(hdrs, "downtime")
            c_cov  = find_col(hdrs, "coverage")
            c_pl   = find_col(hdrs, "packet loss")
            
            result = []
            for row in rows:
                dt = parse_dt(row.get(dt_col, ""))
                if not dt or dt.year != year or dt.month != month: continue
                result.append({
                    "date": dt.strftime("%Y-%m-%d"),
                    "name": sw["name"],
                    "uptime_pct": parse_num(row.get(c_cov, "")) if c_cov else None,
                    "downtime_pct": parse_num(row.get(c_down, "")) if c_down else None,
                    "ping": parse_num(row.get(c_ping, "")) if c_ping else None,
                    "packetloss": parse_num(row.get(c_pl, "")) if c_pl else None,
                })
            return result

        tasks = [fetch_sw_detail(sw) for sw in switches]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        sw_order = {sw["name"]: i for i, sw in enumerate(switches)}
        all_rows = []
        for res in results:
            if not isinstance(res, Exception):
                all_rows.extend(res)
                
        all_rows.sort(key=lambda r: (r["date"], sw_order.get(r["name"], 99)))
        return all_rows
