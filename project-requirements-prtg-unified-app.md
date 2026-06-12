# Project Requirements Document

## Project overview

Dokumen ini mendefinisikan kebutuhan penggabungan dua proyek existing, `daily-report` dan `monthly-report`, menjadi satu aplikasi terpadu berbasis FastAPI untuk kebutuhan internal otomasi screenshot dashboard PRTG dan pembuatan laporan harian maupun bulanan.[cite:1][cite:2]

Aplikasi baru harus menggantikan arsitektur terpisah sebelumnya dengan satu codebase utama, satu alur deployment, dan satu antarmuka yang lebih modern tanpa menghilangkan fitur penting yang sudah ada di kedua proyek lama.[cite:1][cite:2]

## Background

Proyek `daily-report` saat ini berfungsi sebagai backend FastAPI dengan UI sederhana untuk login ke PRTG internal, membuka sejumlah dashboard perangkat tertentu, mengambil screenshot menggunakan Playwright headless, lalu menggabungkan hasilnya ke dalam arsip ZIP untuk diunduh.[cite:1]

Proyek `monthly-report` saat ini berfungsi sebagai aplikasi Flask dengan template UI yang menangani pengambilan historic data sensor berdasarkan `sdate` dan `edate`, perhitungan uptime dan downtime, serta otomasi screenshot yang dijalankan melalui pendekatan asynchronous dan thread worker.[cite:2]

Kondisi saat ini menimbulkan duplikasi logic, perbedaan framework, dan potensi technical debt seperti hardcoded configuration, pemisahan fitur yang tidak ideal, dan alur deployment yang kurang terpadu.[cite:1][cite:2]

## Project goals

Tujuan utama proyek ini adalah membangun satu aplikasi FastAPI yang stabil, mudah dirawat, dan siap dijalankan di lingkungan WSL maupun melalui Docker Compose.[cite:3][cite:4][cite:5]

Tujuan rinci proyek:
- Menggabungkan seluruh fitur penting dari `daily-report` dan `monthly-report` ke dalam satu aplikasi.[cite:1][cite:2]
- Membuat UI baru yang lebih modern, lebih rapi, dan lebih nyaman dipakai untuk operasional internal.[cite:1][cite:2]
- Menghilangkan hardcoded credential, hardcoded device list, dan hardcoded path dari source code final.[cite:1][cite:2]
- Memusatkan konfigurasi perangkat screenshot ke file config terpisah agar mudah dirawat.[cite:1]
- Memisahkan route layer, service layer, config layer, dan database metadata agar codebase lebih bersih dan siap dikembangkan lebih lanjut.[cite:3][cite:4]

## Scope

### In scope

Aplikasi hasil gabungan harus mencakup fitur berikut:
- Dashboard utama.[cite:1][cite:2]
- Screenshot automation sebagai menu terpisah.[cite:1][cite:2]
- Daily report.[cite:2]
- Monthly report.[cite:2]
- Halaman job status dan riwayat proses.[cite:1][cite:2]
- Halaman settings atau informasi koneksi PRTG non-sensitif.[cite:1][cite:2]
- Pengelolaan job metadata menggunakan SQLite.[cite:4]
- Penyimpanan hasil screenshot secara temporary pada folder download/output.[cite:1][cite:4]
- Mekanisme cleanup file temporary setelah download sukses atau melalui kebijakan pembersihan berkala.[cite:1][cite:4]

### Out of scope

Hal-hal berikut tidak menjadi fokus tahap awal:
- Sistem login user ke webapp internal.[cite:1][cite:2]
- Penyimpanan permanen file screenshot di database.[cite:4]
- Sistem multi-user, role-based access, atau audit security enterprise.[cite:3][cite:4]
- Arsitektur worker terdistribusi penuh seperti Celery atau antrean produksi kompleks pada tahap awal, meskipun struktur kode harus siap di-upgrade nanti.[cite:4]

## Users and use cases

Pengguna utama aplikasi adalah operator internal atau engineer yang perlu mengambil screenshot dashboard PRTG, menghasilkan laporan availability, memantau status job, dan mengunduh hasil dalam format yang praktis untuk pelaporan operasional.[cite:1][cite:2]

Use case utama meliputi:
- Menjalankan screenshot satu perangkat atau beberapa perangkat sekaligus.[cite:1]
- Mengunduh hasil screenshot dalam satu file ZIP.[cite:1]
- Menghasilkan laporan harian dan bulanan berdasarkan rentang tanggal.[cite:2]
- Melihat status job berjalan, selesai, atau gagal.[cite:1][cite:2]
- Melakukan penelusuran error saat login PRTG atau saat job gagal dijalankan.[cite:1][cite:2]

## Functional requirements

### 1. Framework and architecture

Aplikasi final harus menggunakan FastAPI sebagai framework backend utama.[cite:3]

Antarmuka web harus menggunakan server-rendered templates berbasis Jinja2 dan static files agar implementasinya tetap stabil, sederhana, dan mudah dipelihara dalam satu codebase utama.[cite:6]

Struktur aplikasi harus memisahkan route handler, business logic, configuration, dan database access ke modul yang berbeda agar tidak terjadi penumpukan logic di satu file besar.[cite:3][cite:6]

### 2. Navigation and pages

Aplikasi harus memiliki navigasi yang jelas dengan minimal menu berikut:
- Dashboard/Home.
- Screenshot Automation.
- Daily Report.
- Monthly Report.
- Job Status/History.
- Settings atau informasi koneksi PRTG non-sensitif.[cite:1][cite:2]

### 3. PRTG connection and authentication

Aplikasi tidak memerlukan login user untuk mengakses webapp internal, tetapi tetap harus melakukan autentikasi ke PRTG internal pada IP jaringan privat sebelum mengambil data atau screenshot.[cite:1][cite:2]

Credential PRTG harus diambil dari file `.env` dan tidak boleh hardcoded di source code final.[cite:7]

Bila sesi login PRTG habis, aplikasi harus mencoba login ulang secara otomatis, lalu menampilkan error yang jelas jika proses autentikasi ulang gagal.[cite:7][cite:8]

Aplikasi diasumsikan dijalankan di lingkungan jaringan yang memang dapat mengakses IP internal PRTG.[cite:1]

### 4. Device configuration

Daftar perangkat screenshot yang sebelumnya hardcoded harus dipindahkan ke file konfigurasi terpusat seperti JSON atau YAML agar penambahan, pengurangan, atau perubahan target tidak memerlukan perubahan logic utama aplikasi.[cite:1]

Konfigurasi perangkat minimal harus mendukung nama perangkat, kategori, urutan pengambilan, URL target, dan opsi lain yang diperlukan untuk otomasi screenshot.[cite:1]

### 5. Screenshot automation

Fitur screenshot automation harus mendukung pemilihan satu perangkat maupun beberapa perangkat sekaligus dari daftar konfigurasi.[cite:1]

Aplikasi harus menjalankan alur login ke PRTG, membuka halaman target, mengambil screenshot dengan Playwright, mengemas hasil ke ZIP, dan menyediakan endpoint atau tombol download bagi pengguna.[cite:1]

Hasil screenshot tidak boleh disimpan permanen sebagai arsip jangka panjang. File hasil hanya disimpan sementara pada folder download atau output temporary.[cite:1][cite:4]

Setelah download berhasil, file dapat dihapus otomatis atau dihapus melalui mekanisme cleanup berdasarkan umur file agar penyimpanan tetap bersih.[cite:1][cite:4]

### 6. Reporting

Aplikasi harus mendukung laporan harian dan bulanan berbasis historic sensor data dari PRTG.[cite:2]

Input tanggal harus mendukung dua cara sekaligus: input manual `sdate` dan `edate`, serta preset cepat seperti `today`, `yesterday`, `this month`, dan `last month`.[cite:2]

Aplikasi harus melakukan kalkulasi uptime, downtime, dan availability percentage berdasarkan data histori yang diambil.[cite:2]

Logic pengambilan data historis dan kalkulasi availability harus ditempatkan pada service layer agar mudah diuji dan dipelihara.[cite:2][cite:3]

### 7. Job tracking

Aplikasi harus memiliki mekanisme pelacakan job untuk proses screenshot dan proses lain yang memerlukan waktu eksekusi lebih lama.[cite:1][cite:4]

Status job minimal harus mencakup `queued`, `running`, `success`, dan `failed`.[cite:1][cite:4]

Metadata job harus disimpan ke SQLite, mencakup minimal:
- `id`
- `type`
- `target_device`
- `requested_at`
- `started_at`
- `finished_at`
- `status`
- `output_filename`
- `error_message`[cite:4]

SQLite hanya digunakan untuk metadata job, progress, dan riwayat, bukan untuk menyimpan binary screenshot atau file ZIP.[cite:4]

### 8. UI behavior

UI baru harus lebih modern dibandingkan project lama, tetapi tetap ringan, jelas, dan fokus pada kebutuhan operasional internal.[cite:1][cite:2]

UI harus menyediakan loading state, empty state, success state, dan error state yang jelas pada fitur utama seperti screenshot, report generation, dan job history.[cite:1][cite:2]

UI harus responsif dan tetap nyaman digunakan pada desktop maupun perangkat dengan lebar layar lebih kecil.[cite:6]

### 9. Deployment and operations

Aplikasi harus mudah dijalankan di WSL sebagai target utama pengembangan lokal.[cite:5]

Aplikasi juga harus disiapkan untuk deployment melalui Docker Compose agar proses setup dan pemindahan environment lebih mudah.[cite:5]

Project final harus menghindari hardcoded path Windows dan hardcoded `localhost` yang bisa menyulitkan akses lintas perangkat atau deployment yang lebih rapi.[cite:5]

## Non-functional requirements

### Maintainability

Codebase harus rapi, modular, dan mudah ditelusuri. Route handler harus tetap tipis, sedangkan business logic utama harus diletakkan di service layer.[cite:3][cite:6]

Konfigurasi sensitif harus dipusatkan di `.env`, dan project harus menyediakan `.env.example` yang aman untuk dibagikan.[cite:7]

### Stability

Solusi tahap awal boleh sederhana untuk eksekusi background process, tetapi tidak boleh rapuh. Struktur implementasi harus memungkinkan upgrade ke job queue yang lebih matang di masa depan tanpa membongkar seluruh aplikasi.[cite:4]

### Security

Credential sensitif tidak boleh ditulis langsung di source code final dan tidak boleh ikut ter-commit ke repository.[cite:7]

Halaman settings yang ditampilkan ke user hanya boleh menampilkan informasi non-sensitif terkait koneksi atau status konfigurasi PRTG.[cite:7]

### Performance

Aplikasi harus cukup responsif untuk penggunaan internal, dengan proses berat seperti screenshot atau pembuatan ZIP tidak memblok alur request utama secara berlebihan.[cite:3][cite:4]

### Portability

Aplikasi harus dapat dijalankan secara konsisten di WSL dan melalui Docker Compose dengan perubahan konfigurasi yang minimal.[cite:5]

## Suggested project structure

Struktur minimum yang direkomendasikan:

```text
app/
  main.py
  routes/
  services/
  templates/
  static/
  core/
  models/
  schemas/
  db/
config/
downloads/
tests/
.env.example
.gitignore
Dockerfile
docker-compose.yml
README.md
```

Struktur ini mendukung pemisahan concern yang lebih baik dan selaras dengan pola modular FastAPI untuk templates, konfigurasi, dan service logic.[cite:3][cite:6]

## Configuration requirements

File `.env` minimal harus memuat host PRTG, username, password, dan pengaturan lain yang terkait koneksi atau folder output temporary.[cite:7]

File konfigurasi perangkat harus menyimpan daftar target screenshot secara terpusat dan mudah diubah tanpa modifikasi source code logic.[cite:1]

## Data retention and cleanup

Kebijakan penyimpanan file harus berbasis temporary output. Screenshot dan file ZIP hanya disimpan selama diperlukan untuk diunduh pengguna.[cite:1][cite:4]

Setelah download sukses, file dapat dihapus langsung. Bila penghapusan langsung tidak dilakukan, sistem harus memiliki cleanup policy terjadwal berdasarkan umur file untuk mencegah penumpukan.[cite:1][cite:4]

Metadata job di SQLite dapat dipertahankan lebih lama untuk kebutuhan audit internal ringan, debugging, dan penelusuran riwayat proses.[cite:4]

## Deliverables

Deliverable minimal project ini mencakup:
- Satu aplikasi FastAPI terpadu.[cite:3]
- UI baru yang lebih modern.[cite:1][cite:2]
- Fitur screenshot automation lengkap.[cite:1]
- Fitur daily dan monthly report lengkap.[cite:2]
- Job history berbasis SQLite metadata.[cite:4]
- Konfigurasi berbasis `.env` dan file config device.[cite:1][cite:7]
- Dockerfile dan `docker-compose.yml`.[cite:5]
- `.gitignore` dan `.env.example`.[cite:7]
- README instalasi, konfigurasi, dan penggunaan.[cite:5]

## Acceptance criteria

Aplikasi dianggap memenuhi requirement minimum jika:
- Seluruh fitur inti dari `daily-report` dan `monthly-report` tersedia dalam satu aplikasi FastAPI.[cite:1][cite:2]
- Login ke PRTG berjalan dengan credential dari `.env`.[cite:7]
- Screenshot satu atau banyak perangkat dapat dijalankan dan hasilnya dapat diunduh sebagai ZIP.[cite:1]
- File hasil screenshot bersifat temporary dan tidak disimpan permanen.[cite:1][cite:4]
- Daily report dan monthly report dapat menghasilkan data berdasarkan rentang tanggal manual maupun preset cepat.[cite:2]
- Uptime, downtime, dan availability percentage berhasil dihitung.[cite:2]
- Status job dan riwayat proses tercatat di SQLite metadata.[cite:4]
- Project dapat dijalankan di WSL dan memiliki opsi menjalankan lewat Docker Compose.[cite:5]
- Tidak ada credential sensitif yang tertanam di source code final.[cite:7]

## Risks and considerations

Risiko utama proyek ini adalah kompleksitas migrasi lintas framework, pengelolaan sesi login PRTG, potensi logic duplikat saat transisi, dan kemungkinan proses background yang terlalu sederhana menjadi bottleneck jika beban meningkat.[cite:1][cite:2][cite:4]

Pendekatan implementasi yang disarankan adalah migrasi bertahap dengan audit terlebih dahulu, lalu pemetaan fitur, refactor modular, validasi manual, dan finalisasi deployment setelah struktur inti stabil.[cite:3][cite:4]
