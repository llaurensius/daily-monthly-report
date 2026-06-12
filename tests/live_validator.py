import asyncio
import os
import sys
import httpx
from playwright.async_api import async_playwright

# Import app modules safely
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
try:
    from app.core.config import settings
    from app.services.prtg_client import PRTGClient
except Exception as e:
    print(f"[FAILED] Gagal memuat aplikasi. Pastikan .env sudah dikonfigurasi. Detail: {e}")
    sys.exit(1)

async def check_host_reachability():
    print(f"\n[1] Memeriksa konektivitas ke host: {settings.PRTG_HOST}")
    if "10.22" in settings.PRTG_HOST or "mock" in settings.PRTG_HOST:
         print("⚠️ [WARNING] Host terlihat seperti IP bawaan example atau mock. Jika ini bukan IP asli, tes akan gagal.")
         
    try:
        async with httpx.AsyncClient(verify=False, timeout=5.0) as client:
            resp = await client.get(settings.PRTG_HOST)
            print(f"[OK] Host dapat dijangkau. Status HTTP: {resp.status_code}")
            return True
    except Exception as e:
        print(f"[FAILED] Host tidak dapat dijangkau. Anda mungkin tidak berada dalam VPN PRTG. Detail: {e}")
        return False

async def check_api_login():
    print(f"\n[2] Memeriksa otentikasi API PRTG dengan Passhash")
    client = PRTGClient()
    try:
        # Panggil endpoint API sederhana untuk cek autentikasi
        headers, rows = await client.get_historic_data("0", "2026-06-01-00-00-00", "2026-06-01-01-00-00")
        print(f"[OK] Autentikasi API berhasil (Passhash valid).")
        return True
    except httpx.HTTPStatusError as e:
        # PRTG melempar 302 dengan pesan 'object cannot be used' jika id=0, ini menandakan auth BERHASIL
        if e.response.status_code == 302 and "error.htm" in e.response.headers.get("location", ""):
            print(f"[OK] Autentikasi API berhasil (Passhash valid, Sensor ID 0 wajar ditolak).")
            return True
        print(f"[FAILED] Gagal HTTP API: {e}")
        return False
    except Exception as e:
        print(f"[FAILED] Gagal login / mengambil data API. Periksa PRTG_PASSHASH. Detail: {e}")
        return False

async def check_playwright_login():
    print(f"\n[3] Memeriksa aliran Login Screenshot (Browser Headless)")
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(ignore_https_errors=True)
            page = await context.new_page()
            
            print("    -> Navigasi ke halaman login...")
            await page.goto(f"{settings.PRTG_HOST}/index.htm", timeout=10000)
            
            print("    -> Mengisi form login...")
            await page.fill("input[name='username']", settings.PRTG_USERNAME)
            await page.fill("input[name='password']", settings.PRTG_PASSWORD)
            await page.click("input[type='submit']")
            
            print("    -> Menunggu verifikasi sesi masuk...")
            try:
                await page.wait_for_load_state("networkidle", timeout=15000)
                if "index.htm" not in page.url.lower() and "error" not in page.url.lower():
                    print(f"[OK] Login Playwright berhasil. Dialihkan ke: {page.url}")
                    result = True
                else:
                    await page.screenshot(path="playwright_debug.png", full_page=True)
                    print(f"[FAILED] Login tertahan di {page.url}. Cek file 'playwright_debug.png' untuk melihat masalahnya.")
                    result = False
            except Exception as e:
                await page.screenshot(path="playwright_debug.png", full_page=True)
                print(f"[FAILED] Waktu habis. Cek file 'playwright_debug.png'. Detail: {e}")
                result = False
                
            await browser.close()
            return result
    except Exception as e:
        print(f"[FAILED] Flow Playwright gagal dieksekusi. Detail: {e}")
        return False

async def main():
    print("==================================================")
    print("   LIVE VALIDATION CHECKLIST - PRTG ENVIRONMENT")
    print("==================================================")
    
    # Validasi bahwa .env bukan kosong
    if not os.environ.get("PRTG_HOST") and not getattr(settings, "PRTG_HOST", None):
        print("[FAILED] File .env belum diatur atau PRTG_HOST kosong.")
        return

    reachable = await check_host_reachability()
    if not reachable:
        print("\n[KESIMPULAN] Tes Live dihentikan karena host PRTG tidak terjangkau.")
        return
        
    await check_api_login()
    await check_playwright_login()
    print("\n==================================================")
    print("Selesai menjalankan Live Validation.")

if __name__ == "__main__":
    asyncio.run(main())
