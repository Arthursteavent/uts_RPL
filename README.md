# PantauPangan - Dashboard Pemantauan Harga Pangan Nasional Real-time

> Proyek Ujian Tengah Semester (UTS) Mata Kuliah Rekayasa Perangkat Lunak (IF119)  
> Program Studi Informatika &bull; Semester Ganjil 2026/2027  
> Dosen Pengampu: Anas Nasrulloh, M.Kom. &bull; Ketua Program Studi: Irwan Siswanto, M.Kom.

---

## 📌 Ringkasan Eksekutif

**PantauPangan** adalah platform prototipe website berbasis Python **Flask** yang menyajikan visualisasi data harga pangan pokok secara **real-time** dari API resmi **Badan Pangan Nasional (Bapanas)** Republik Indonesia. Sistem ini dirancang untuk mengatasi masalah asimetri informasi dan volatilitas harga pangan dengan menyediakan analitik tingkat produsen, pedagang grosir, dan konsumen eceran.

### Fitur Utama:
1. **Real-time Live Data Stream & Caching**: Mengambil data langsung dari endpoint API Bapanas dengan background polling otomatis tiap 30 detik dan indikator status *Live*.
2. **Graceful Degradation (Offline Fallback)**: Jika koneksi API eksternal terputus atau timeout, sistem otomatis beralih menyajikan data *snapshot* lokal tanpa *crash*.
3. **Multi-level Rantai Pasok**: Pemantauan 3 level harga pangan: Produsen (14 komoditas), Grosir (13 komoditas), dan Konsumen/Eceran (27 komoditas).
4. **Interactive Executive Dashboard**:
   - 5 Kartu Metrik KPI (Total Komoditas, Rerata Harga, Rerata Perubahan %, Kenaikan Tertinggi, Penurunan Tertinggi).
   - Visualisasi Interaktif Chart.js (Grafik Batang Perbandingan Harga & Grafik Donat Distribusi Tren).
   - Pencarian Instan (*Real-time Debounce Search*).
   - Filter Tren (Naik/Inflasi, Turun/Deflasi, Stabil) & Pengurutan Dinamis.
   - Switcher Tampilan: Tampilan Kartu Visual (*Card Grid View*) & Tampilan Tabel Komprehensif (*Table View*).
   - Modal Analisis Detail Komoditas beserta rekomendasi wawasan pasar.
5. **Ekspor Data CSV**: Mengunduh data komoditas terfilter ke format `.csv` dengan sekali klik.
6. **Halaman Dokumentasi Terintegrasi**: Halaman `/spesifikasi` (SRS & matriks 5 pengujian) dan `/tentang` (konsep RPL, CPL/CPMK, & stakeholder).

---

## 🛠️ Struktur Direktori Proyek

```
python_uts/
├── app.py                     # Entry point Flask web server & REST API
├── backend.py                 # Core business logic: Realtime fetcher, caching, KPI formula
├── run.sh                     # Script peluncur otomatis 1-klik
├── update_data.py             # Skrip CLI pembaruan snapshot lokal Bapanas
├── test_app.py                # Test suite otomatis (6 skenario uji)
├── requirements.txt           # Dependensi pustaka Python
├── LAPORAN_UTS.md             # Dokumen Laporan Lengkap UTS (Soal 1 s.d. 6)
├── .env                       # File konfigurasi lingkungan
├── data/                      # Direktori penyimpanan snapshot offline cadangan
│   ├── bapanas_prices_snapshot.json       # Snapshot Level 1 (Produsen)
│   ├── bapanas_prices_snapshot_lvl2.json  # Snapshot Level 2 (Grosir)
│   └── bapanas_prices_snapshot_lvl3.json  # Snapshot Level 3 (Konsumen)
├── static/
│   ├── css/
│   └── js/
│       └── app.js             # Controller interaktif (Realtime polling, Chart.js)
└── templates/
    ├── base.html              # Layout utama (Navbar, Live indicator, Footer)
    └── index.html             # Dashboard interaktif, KPI cards, charts, & detail modal
```

---

## 🚀 Panduan Menjalankan Aplikasi Secara Lokal

### 1. Prasyarat Sistem
- Python 3.10 atau versi lebih baru.
- Virtual Environment (`venv`).

### 2. Instalasi Dependensi
Aktifkan virtual environment Anda dan pasang dependensi:
```bash
# Aktifkan venv (macOS/Linux)
source .venv/bin/activate

# Pasang pustaka dari requirements.txt
pip install -r requirements.txt
```

### 3. Konfigurasi Lingkungan (`.env`)
Pastikan file `.env` telah tersedia dengan isi konfigurasi port (default port `5050` untuk menghindari bentrokan AirPlay pada macOS):
```env
FLASK_HOST=127.0.0.1
FLASK_PORT=5050
FLASK_DEBUG=True
CACHE_TTL_SECONDS=30
BAPANAS_API_URL_TEMPLATE=https://api-panelhargav2.badanpangan.go.id/api/front/harga-pangan-informasi?level_harga_id={level_id}
SECRET_KEY=uts-rekayasa-perangkat-lunak-if-eksekutif-2026
```

### 4. Menjalankan Server Flask
Jalankan aplikasi dengan **salah satu cara otomatis** berikut:
```bash
# Cara 1 (Paling Mudah): Gunakan script peluncur otomatis
./run.sh

# Cara 2: Jalankan langsung dengan python3 (otomatis mendeteksi .venv)
python3 app.py
```
Akses aplikasi melalui browser:
- **Dashboard Utama:** `http://127.0.0.1:5050/`
- **Spesifikasi SRS & Skenario Uji:** `http://127.0.0.1:5050/spesifikasi`
- **Tentang Sistem & Konsep RPL:** `http://127.0.0.1:5050/tentang`

### 5. Memperbarui Snapshot Data Secara Manual (CLI)
Jika ingin memperbarui seluruh berkas snapshot cadangan dari Bapanas melalui terminal:
```bash
python update_data.py
```

### 6. Menjalankan Pengujian Otomatis (Testing)
Aplikasi dilengkapi skenario uji otomatis untuk memvalidasi seluruh kriteria penerimaan:
```bash
python -m unittest test_app.py -v
```
*Hasil: 6 Skenario Uji Lulus 100% (TC-01 hingga TC-06).*

---

## 📊 Sumber Data & Lisensi

- **Penyedia Data:** Badan Pangan Nasional (Bapanas) Republik Indonesia.
- **Portal Resmi:** [https://panelharga.badanpangan.go.id](https://panelharga.badanpangan.go.id)
- **Endpoint API:** `https://api-panelhargav2.badanpangan.go.id/api/front/harga-pangan-informasi`
- **Tingkat Data:** Nasional (Produsen, Grosir, Eceran).
- **Penggunaan Etis:** Data bersifat terbuka untuk publik (*Open Data*) guna transparansi komoditas pangan pokok; tidak mengumpulkan informasi data pribadi (Non-PII).
