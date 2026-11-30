# Dokumentasi Sumber Data & Lisensi Dataset

## 1. Identitas Sumber Data
- **Penyedia Data:** Badan Pangan Nasional (Bapanas) Republik Indonesia
- **Unit Pengelola:** Direktorat Stabilisasi Pasokan dan Harga Pangan
- **Portal Resmi:** [https://panelharga.badanpangan.go.id](https://panelharga.badanpangan.go.id)
- **Endpoint API:** `https://api-panelhargav2.badanpangan.go.id/api/front/harga-pangan-informasi`
- **Tanggal Akses & Pemutakhiran:** 30 November 2026 (Diperbarui secara harian dan real-time)

## 2. Tingkatan Pasar yang Dicakup
1. **Tingkat Produsen (`level_harga_id=1`):** 14 Komoditas pangan pokok (Gabah Kering Panen, Gabah Kering Giling, Beras Medium, Jagung, Bawang Merah, Cabai Merah Keriting, Cabai Rawit Merah, Sapi Hidup, Daging Ayam Ras, Telur Ayam Ras, dll).
2. **Tingkat Pedagang Grosir (`level_harga_id=2`):** 13 Komoditas pangan pokok pasar induk.
3. **Tingkat Konsumen / Eceran (`level_harga_id=3`):** 27 Komoditas pangan pokok pasar tradisional dan ritel modern.

## 3. Ketentuan Penggunaan & Etika Data
- Data merupakan data terbuka (*Open Data*) yang disediakan secara resmi oleh pemerintah Republik Indonesia untuk kepentingan transparansi harga dan stabilisasi pangan nasional.
- Sistem PantauPangan tidak melakukan scraping ilegal dan tidak mengumpulkan informasi data pribadi (*Non-PII compliant*).
- Sistem menerapkan pembatasan *in-memory cache* 30 detik untuk menghormati kapasitas server publik Badan Pangan Nasional (*Fair API Usage*).

## 4. Langkah Pemuatan Data
- **Real-time Streaming:** Aplikasi Flask secara otomatis mengambil data terkini via fungsi `fetch_live_data(level_id)` pada `backend.py`.
- **Offline Snapshot Fallback:** File JSON snapshot pada direktori ini (`bapanas_prices_snapshot*.json`) berfungsi sebagai data cadangan lokal jika terjadi *downtime* atau kendala jaringan internet.
- **Pembaruan Manual via CLI:** Jalankan perintah `python update_data.py` untuk memperbarui seluruh file snapshot secara manual.
