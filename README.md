# PRTG Unified Automation & Reporting App

Sebuah aplikasi web berbasis Python (FastAPI + Playwright) yang dirancang khusus untuk mengotomatiskan pengambilan data *screenshot* perangkat (Daily/Monthly) serta menarik laporan metrik historis dari server Paessler PRTG Network Monitor.

Aplikasi ini menyederhanakan tugas rutin jaringan dengan cara:
- Melakukan login ke PRTG dan men-*screenshot* grafik (Sensor, Uptime, Traffic).
- Mengekspor data *historic* (seperti CPU, RAM, Ping, Packet Loss) dari berbagai grup perangkat (PaloAlto, Checkpoint, Core Router, Core Switch, Switch ToR).
- Menyediakan UI *dashboard* untuk memantau status otomatisasi dan manajemen *job history*.

---

## 🎯 Fitur Utama
1. **Automation Screenshot**: Men-*screenshot* elemen tertentu dari halaman PRTG secara asinkronus dan menggabungkannya ke dalam sebuah *file* ZIP. Tersedia mode **Daily** (seluruh perangkat sekaligus) dan **Monthly** (berdasarkan rentang tanggal).
2. **Data Extraction (Reports)**: Mengambil data metrik (Historic Data API) dan menampilkannya pada tabel yang responsif.
3. **Export to Excel**: Laporan *Daily* dan *Monthly* dapat diekspor langsung menjadi *file* `.xlsx` yang terstruktur rapi untuk pelaporan lanjutan.
4. **Concurrency & Speed**: Dibangun di atas fondasi `FastAPI` dan `asyncio` yang memastikan proses *screenshot* dan tarik data berjalan cepat (simultan).
5. **Background Cleanup**: Otomatis menghapus *file* sisa unduhan setelah 60 menit agar *storage* tidak penuh.

---

## 📁 Struktur Folder Utama
```text
.
├── app/
│   ├── core/           # Konfigurasi aplikasi & mapping perangkat (devices.yaml)
│   ├── db/             # Modul inisiasi database SQLite
│   ├── models/         # SQLAlchemy ORM Models
│   ├── routes/         # Endpoint API & router halaman HTML
│   ├── schemas/        # Validasi Pydantic
│   ├── services/       # Logika inti: Playwright, PRTG Client, Reporting
│   ├── static/         # Aset statis (CSS, JS)
│   └── templates/      # Jinja2 HTML Templates
├── config/             # Folder konfigurasi eksternal
├── downloads/          # (Otomatis) Lokasi file ZIP tersimpan
├── screenshots/        # (Otomatis) Lokasi sementara gambar screenshot
├── tests/              # Folder pengujian otomatis (Pytest)
├── .env.example        # Template konfigurasi Environment
├── docker-compose.yml  # File deployment Docker
├── Dockerfile          # Definisi image Docker
└── requirements.txt    # Daftar dependensi Python
```

---

## 💻 Prasyarat Sistem
Aplikasi ini mendukung OS **Linux/WSL** maupun **macOS**.  
- **Python:** Versi `3.10` atau lebih baru.
- **Sistem Operasi Windows:** Harus menggunakan **WSL** (Windows Subsystem for Linux) karena kompatibilitas Playwright Chromium berjalan paling mulus pada environment Linux.
- **Docker:** (Opsional) Jika ingin menjalankan via *container*.

> [!WARNING]
> Aplikasi ini memerlukan akses jaringan langsung ke Host Server PRTG Anda (misalnya `10.1.105.26`). Komputer yang menjalankan aplikasi ini **WAJIB** terhubung ke jaringan internal/VPN yang sama dengan PRTG.

---

## 🛠️ Cara Instalasi via WSL (Untuk Pengguna Windows)

Panduan ini ditujukan bagi Anda yang menggunakan OS Windows dan ingin menjalankan aplikasi ini secara lokal (Native/Tanpa Docker) menggunakan WSL.

### 1. Memastikan & Menginstal WSL
1. Buka **PowerShell** (Run as Administrator).
2. Ketik perintah berikut untuk memeriksa apakah WSL sudah terinstal:
   ```bash
   wsl -l -v
   ```
3. Jika belum ada atau Anda belum memiliki distribusi Linux (misal: Ubuntu), jalankan:
   ```bash
   wsl --install -d Ubuntu
   ```
4. *Restart* komputer jika diminta. Setelah selesai, buka aplikasi **Ubuntu** dari *Start Menu*, lalu buat *username* dan *password* UNIX Anda.

### 2. Update Sistem & Install Prasyarat
Di dalam terminal **Ubuntu (WSL)**, jalankan:
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install python3 python3-pip python3-venv git -y
```

### 3. Clone Repository
Pindahkan posisi direktori Anda ke tempat yang Anda inginkan (contoh: *Home*), lalu unduh proyek ini:
```bash
cd ~
git clone <URL_GITHUB_REPOSITORY_ANDA>
cd daily-monthly-report
```

### 4. Setup Python Virtual Environment (.venv)
Membangun lingkungan virtual sangat penting agar pustaka aplikasi ini tidak bentrok dengan aplikasi Python lainnya.
```bash
# Membuat virtual environment
python3 -m venv .venv

# Mengaktifkan virtual environment (Wajib dilakukan setiap membuka terminal baru)
source .venv/bin/activate
```
*(Indikator keberhasilan: Terminal Anda akan memiliki awalan `(.venv)`).*

### 5. Install Dependencies (Termasuk Playwright)
```bash
# Instal modul Python
pip install -r requirements.txt

# Instal browser headless Chromium untuk fitur Screenshot
playwright install chromium
playwright install-deps
```

### 6. Setup Konfigurasi (.env)
Aplikasi membutuhkan beberapa konfigurasi *credential*. Salin *file* contoh (template) menjadi *file* aktif:
```bash
cp .env.example .env
```
Buka file `.env` menggunakan editor teks (contoh: `nano .env`) dan isi nilai-nilai berikut:
- `PRTG_HOST`: Alamat IP/URL PRTG (contoh: `https://10.1.105.26`).
- `PRTG_USERNAME`: Username akun PRTG Anda.
- `PRTG_PASSWORD`: Password asli Anda (dibutuhkan agar Playwright dapat login *front-end*).
- `PRTG_PASSHASH`: Passhash API (Dapatkan dari profil PRTG Anda, digunakan untuk mempercepat penarikan data API).

### 7. Menjalankan Aplikasi Secara Lokal
Setelah `.env` terisi dengan benar, jalankan server:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
Aplikasi kini berjalan di *port* `8000`.

### 8. Membuka Aplikasi & Akses dari Komputer Lain
- Buka browser di komputer Windows Anda dan kunjungi: **`http://localhost:8000`**
- **Mengakses dari perangkat lain (HP/Laptop lain):** Karena server berjalan di `0.0.0.0`, rekan kerja Anda di jaringan kantor yang sama dapat membuka browser dan mengetikkan `http://<IP_KOMPUTER_ANDA>:8000` (contoh: `http://192.168.1.15:8000`).

*(Untuk menghentikan server, tekan `CTRL + C` di terminal WSL Anda).*

---

## 🐳 Menjalankan via Docker Compose (Opsional)

Jika Anda lebih memilih kepraktisan *container* (dan sudah memiliki Docker Desktop terintegrasi dengan WSL):

1. Pastikan *file* `.env` Anda sudah terbuat dan dikonfigurasi.
2. Build dan jalankan *container* sebagai background service:
   ```bash
   docker-compose up -d --build
   ```
3. Aplikasi akan langsung tersedia di **`http://localhost:8001`** (Perhatikan: Port eksternal untuk Docker dikonfigurasi ke `8001` sesuai *file* `docker-compose.yml`).
4. Untuk melihat log / error jika terjadi sesuatu:
   ```bash
   docker-compose logs -f web
   ```
5. Untuk mematikan server:
   ```bash
   docker-compose down
   ```

---

## 🧹 Lokasi & Cleanup File Sementara
- Fitur *Screenshot* akan menaruh gambar potongannya sementara di dalam folder `screenshots/`.
- Setelah digabung menjadi ZIP, *file* akhirnya diletakkan di `downloads/`.
- **Auto Cleanup**: Setiap 60 menit, sistem (via *background task* FastAPI) akan membersihkan ZIP dan tangkapan layar yang sudah berusia lebih dari 1 jam. Anda tidak perlu repot membersihkannya secara manual.
- **Manual Cleanup**: Tersedia juga tombol "Clear All History" di menu **Job History** untuk menghapus *log database* SQLite beserta sisa *file* fisik di *storage*.

---

## 🧪 Pengujian (Testing)
Proyek ini dilengkapi dengan skrip *unit testing*. Pastikan Anda berada dalam *virtual environment*, lalu jalankan:
```bash
pytest tests/
```

---

## ⚠️ Troubleshooting & Known Limitations

**1. Screenshot sering Timeout / Loading Terus Menerus**
* **Penyebab**: Grafis PRTG (AJAX) membutuhkan waktu lambat untuk di-*render* karena koneksi jaringan.
* **Solusi**: Sistem menggunakan *Hard Wait* (Delay tetap 2 detik per grafis). Jika server PRTG Anda sedang sangat sibuk/lambat, pertimbangkan untuk meningkatkan jeda `asyncio.sleep(2.0)` menjadi `3.0` atau `4.0` di *file* `app/services/screenshot_svc.py`.

**2. Playwright Error: `Executable doesn't exist at...`**
* **Penyebab**: Chromium belum terinstal sempurna di environment Anda.
* **Solusi**: Jalankan perintah `playwright install chromium` di WSL Anda. Jika menggunakan Docker, *image* Microsoft Playwright bawaan seharusnya sudah menutup masalah ini (pastikan `docker-compose up --build` dilakukan saat pindah versi mesin).

**3. Gagal Login (Bad Credentials)**
* **Gejala**: Menarik laporan tabel berhasil, tetapi melakukan *Screenshot* selalu gagal.
* **Penyebab**: Penarikan tabel menggunakan `PRTG_PASSHASH`, sedangkan *Screenshot* Playwright mensimulasikan browser nyata sehingga **wajib** menggunakan `PRTG_PASSWORD` berupa teks bersih (*clear text*). Periksa kembali `.env` Anda.

**4. Limitasi: "All Switch ToR" Data Format**
* Struktur sensor PRTG untuk perangkat *Switch ToR* berbeda dengan *Core Router* atau *Firewall*. Pengambilan data "All Switch ToR" tidak menghasilkan kolom metrik *CPU* atau *Memory*, melainkan kolom *Ping Time* dan *Uptime* untuk ke-10 Switch tersebut sekaligus. Ini di-desain demikian (*Hardcoded logic*) sesuai kebutuhan spesifik topologi jaringan Anda.
