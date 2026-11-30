# LAPORAN TUGAS PROYEK UJIAN TENGAH SEMESTER (UTS)
## MATA KULIAH REKAYASA PERANGKAT LUNAK (IF119)
### SEMESTER GANJIL TAHUN AKADEMIK 2026/2027

---

**Tema Proyek:** Perancangan dan Prototipe Website Berbasis Data untuk Menyelesaikan Permasalahan Pengguna  
**Judul Sistem:** *PantauPangan: Dashboard Intelijen dan Pemantauan Fluktuasi Harga Pangan Nasional Berbasis Real-time API Badan Pangan Nasional*  
**Program Studi:** Informatika (Kelas Eksekutif)  
**Dosen Pengampu:** Anas Nasrulloh, M.Kom.  
**Ketua Program Studi:** Irwan Siswanto, M.Kom.  

---

## 1. SOAL 1 (C4) — IDENTIFIKASI MASALAH DAN KONSEP RPL (Bobot: 15%)

### 1.1 Permasalahan Nyata, Pihak Terdampak, dan Signifikansi Masalah
Pangan merupakan komoditas strategis yang menyangkut stabilitas ekonomi dan kesejahteraan masyarakat. Di Indonesia, harga bahan pangan pokok—seperti beras, cabai merah, bawang, daging sapi, telur ayam, dan minyak goreng—kerap mengalami fluktuasi tajam yang dipicu oleh faktor anomali cuaca, keterbatasan logistik antar-pulau, serta spekulasi pasar. 

Pihak-pihak yang mengalami dampak langsung meliputi:
1. **Petani dan Produsen:** Sering dirugikan oleh asimetri informasi di mana harga jual di tingkat penggilingan/kebun ditekan rendah oleh perantara (tengkulak).
2. **Pelaku UMKM Kuliner dan Konsumen Rumah Tangga:** Kesulitan memperkirakan biaya operasional dan pengeluaran harian akibat lonjakan harga yang mendadak tanpa peringatan dini.
3. **Pengambil Kebijakan Logistik:** Membutuhkan data pergerakan harian yang akurat untuk intervensi operasi pasar murah atau relokasi stok cadangan pangan pemerintah.

Signifikansi masalah ini sangat tinggi karena keterlambatan dalam mendeteksi lonjakan harga pangan dapat memicu inflasi pangan (*volatile food inflation*), menurunkan daya beli masyarakat miskin, dan mengganggu ketahanan pangan nasional.

### 1.2 Mengapa Solusi Memerlukan Pendekatan Rekayasa Perangkat Lunak (RPL)
Mengatasi permasalahan ini tidak cukup hanya dengan program skrip sekali jalan (*one-off script*). Fluktuasi harga terjadi setiap hari di berbagai tingkatan pasar, sehingga dibutuhkan perangkat lunak yang berkelanjutan (*sustainable software*) dengan atribut kualitas standar ISO/IEC 25010:
- **Functionality:** Sistem secara kontinu mengambil data real-time, menghitung gap perubahan harian, memilah arah tren, serta mengagregasi indikator statistik kunci (KPI).
- **Usability:** Data disajikan melalui antarmuka eksekutif modern yang bersih, visualisasi grafik interaktif, indikator live badge, dan kartu ringkasan yang mudah dipahami oleh pengguna awam maupun analis profesional.
- **Reliability & Fault Tolerance:** Sistem menerapkan mekanisme *graceful degradation*. Jika API eksternal pemerintah mengalami gangguan, keterlambatan, atau *down*, perangkat lunak otomatis mengalihkan sumber ke *snapshot* lokal tanpa mengalami *crash* atau *blank screen*.
- **Performance:** Penerapan caching sisi server (*TTL in-memory cache*) dan *client-side debounce* memastikan waktu muat di bawah 1 detik serta mencegah *rate-limiting*.
- **Maintainability & Modularity:** Arsitektur memisahkan logika bisnis (`backend.py`), controller web server (`app.py`), dan antarmuka visual (`templates/` dan `static/js/app.js`), memudahkan pemeliharaan dan pengayaan fitur di masa depan.

### 1.3 Tujuan Proyek dan Indikator Keberhasilan yang Terukur
**Tujuan Proyek:** Mengembangkan prototipe website berbasis Python Flask yang menyajikan data fluktuasi harga komoditas pangan nasional secara real-time, transparan, dan interaktif guna mendukung pengambilan keputusan logistik pangan.

**Indikator Keberhasilan:**
1. **Kecepatan Akses & Latensi:** Sistem mampu memuat antarmuka dashboard dan menyajikan data harga secara real-time dalam waktu rata-rata $\le 1.2$ detik pada koneksi internet normal.
2. **Efektivitas Fitur Eksplorasi Data:** Fitur pencarian instan (*debounce* 150ms), penyaringan tren (Naik, Turun, Stabil), dan pengurutan dinamis berfungsi 100% tanpa memerlukan *page reload* penuh.
3. **Keandalan Layanan (Reliability):** Memiliki tingkat toleransi kegagalan 100% pada skenario *network disconnect*, di mana sistem berhasil menyajikan data cadangan dari *snapshot* lokal disertai peringatan transparan.

### 1.4 Sumber Dataset, URL, Bentuk Data, dan Potensi Keterbatasan
- **Sumber Data:** Panel Harga Pangan — Badan Pangan Nasional (Bapanas) Republik Indonesia.
- **URL Endpoint API:** `https://api-panelhargav2.badanpangan.go.id/api/front/harga-pangan-informasi`
- **Bentuk Data:** Data terstruktur dalam format JSON (*REST API response*), mencakup atribut: nama komoditas, satuan resmi, harga hari ini, harga kemarin, selisih nominal, persentase gap, arah tren, dan tautan ikon grafis.
- **Volume Data:** 14 komoditas tingkat Produsen, 13 komoditas tingkat Pedagang Grosir, dan 27 komoditas tingkat Konsumen/Eceran.
- **Keterbatasan / Potensi Bias:** Data yang disajikan merupakan rata-rata agregat nasional harian yang dikumpulkan dari sampel pasar terpilih; tidak merepresentasikan disparitas harga antar-wilayah terpencil atau pulau-pulau 3T (Tertinggal, Terdepan, dan Terluar).

---

## 2. SOAL 2 (C4–C6) — ANALISIS STAKEHOLDER DAN KEBUTUHAN PENGGUNA (Bobot: 20%)

### 2.1 Analisis Pemangku Kepentingan (Stakeholder)
| No | Stakeholder | Peran dalam Sistem | Kebutuhan Utama | Pengaruh terhadap Sistem |
|:--:|:---|:---|:---|:---|
| 1 | **Konsumen & Pelaku UMKM** | Pengguna akhir (pembeli bahan baku pangan) | Memantau lonjakan harga harian untuk menghemat biaya belanja dan kalkulasi HPP produk. | **Tinggi:** Menentukan desain antarmuka agar sederhana, responsif di HP, dan mudah dibaca. |
| 2 | **Petani & Produsen Pangan** | Penyedia komoditas hulu | Mengetahui harga pasar wajar tingkat produsen guna mencegah pemotongan harga sepihak oleh tengkulak. | **Sedang-Tinggi:** Menuntut pemisahan filter data tingkat Produsen secara khusus. |
| 3 | **Analis Logistik & Pengambil Kebijakan** | Pemantau stabilitas pangan nasional | Mengakses agregat data makro, tren inflasi harian, perbandingan harga antar-rantai pasok, dan ekspor CSV. | **Tinggi:** Membutuhkan metrik ringkasan (KPI), grafik tren visual, dan fitur unduhan data. |

### 2.2 Teknik Elisitasi Kebutuhan
Elisitasi kebutuhan dilakukan melalui teknik **Analisis Konteks Data Pasar dan Observasi Kebutuhan Pengguna**:
- Meneliti arsitektur penyajian informasi pada portal resmi Bapanas dan mendokumentasikan hambatan pengguna (antarmuka resmi lambat, navigasi berjenjang rumit, dan tidak adanya visualisasi perbandingan cepat).
- Memvalidasi asumsi bahwa pengguna membutuhkan dashboard "sekali pandang" (*at-a-glance*) yang langsung menonjolkan komoditas mana yang mengalami lonjakan tertinggi (*top gainer*) dan penurunan terdalam (*top loser*).

### 2.3 Rumusan Kebutuhan Sistem

#### A. Kebutuhan Fungsional (Functional Requirements)
- **FR-01:** Sistem harus mampu mengambil data harga pangan secara real-time dari API resmi Bapanas berdasarkan level rantai pasok (Produsen, Grosir, Konsumen) dan mengaktifkan *fallback snapshot* jika API tidak dapat diakses.
- **FR-02:** Sistem harus menyediakan fitur pencarian teks (*text query search*) secara instan dengan mekanisme *debounce* untuk menyaring nama komoditas.
- **FR-03:** Sistem harus mampu menyaring komoditas berdasarkan status pergerakan harga (Semua, Naik/Inflasi, Turun/Deflasi, Stabil) dan mengurutkannya berdasarkan nama, nominal harga, maupun persentase perubahan.
- **FR-04:** Sistem harus menghitung dan menampilkan indikator kinerja utama (KPI) secara otomatis: total komoditas terpantau, rerata harga, rerata pergeseran persen, komoditas lonjakan tertinggi, dan komoditas penurunan terdalam.
- **FR-05:** Sistem harus menyediakan visualisasi data grafis interaktif (grafik batang perbandingan harga kemarin vs hari ini dan grafik donat distribusi pergerakan harga).
- **FR-06:** Sistem harus menyediakan fitur ekspor data harga ke dalam format file *Comma-Separated Values* (CSV).

#### B. Kebutuhan Non-Fungsional (Non-Functional Requirements)
- **NFR-01 (Performance):** Waktu respon pemuatan data dan rendering antarmuka sisi klien harus di bawah 1.5 detik pada jaringan standar. Waktu jeda debounce pencarian tidak lebih dari 200 milidetik.
- **NFR-02 (Reliability & Availability):** Ketersediaan dashboard mencapai 99.9% dengan implementasi *graceful degradation*, di mana kegagalan API eksternal tidak menimbulkan *HTTP 500 server crash*.
- **NFR-03 (Usability & Responsiveness):** Antarmuka berbasis Tailwind CSS harus adaptif dan proporsional saat dibuka pada resolusi ponsel pintar (360px) hingga layar monitor desktop (1920px).
- **NFR-04 (Security & Privacy):** Sistem tidak mengumpulkan data identitas pengguna (*No PII collected*). Seluruh konfigurasi server dan endpoint rahasia diisolasi dalam berkas lingkungan `.env`.

### 2.4 Prioritisasi Kebutuhan (Metode MoSCoW)
- **Must Have:** FR-01 (Pengambilan data real-time & fallback), FR-02 (Pencarian komoditas), FR-04 (Perhitungan KPI), NFR-01 (Performa respon), NFR-02 (Keandalan).  
  *Alasan:* Merupakan kapabilitas fundamental agar sistem berfungsi sebagai media pemantauan harga.
- **Should Have:** FR-03 (Penyaringan tren dan pengurutan dinamis), FR-05 (Visualisasi grafik Chart.js), NFR-03 (Responsivitas antarmuka).  
  *Alasan:* Memberikan nilai analitik visual yang signifikan bagi analis dan pengguna eksekutif.
- **Could Have:** FR-06 (Ekspor data ke format CSV), Tampilan switcher tabel vs kartu.  
  *Alasan:* Fitur pelengkap yang mempermudah pengolahan data sekunder di luar website.
- **Won't Have (untuk rilis UTS ini):** Prediksi harga berbasis Machine Learning multi-tahun (akan dikembangkan pada tugas akhir/skripsi).

---

## 3. SOAL 3 (C4) — PEMILIHAN MODEL PROSES PENGEMBANGAN (Bobot: 15%)

### 3.1 Perbandingan Model Proses Pengembangan
| Kriteria Evaluasi | Model Waterfall | Model Agile (Iterative / Scrum) |
|:---|:---|:---|
| **Stabilitas Kebutuhan** | Membutuhkan spesifikasi lengkap dan beku (*frozen requirements*) sejak awal. | Sangat toleran terhadap perubahan kebutuhan pengguna di tengah jalan. |
| **Keterlibatan Pengguna & Umpan Balik** | Umpan balik baru terjadi di fase akhir setelah perangkat lunak selesai dibangun. | Umpan balik berkelanjutan pada setiap akhir sprint / iterasi kerja. |
| **Waktu & Sumber Daya** | Kaku; keterlambatan satu tahap menghambat seluruh fase berikutnya. | Adaptif; menghasilkan prototipe fungsional secara cepat dan bertahap. |
| **Pengelolaan Risiko Teknis** | Risiko tinggi; integrasi terlambat dapat memicu kegagalan sistem fatal di akhir. | Risiko rendah; verifikasi API dan fungsionalitas diuji sedini mungkin di iterasi awal. |

### 3.2 Model yang Dipilih dan Alasan Pemilihannya
Model proses yang dipilih untuk proyek PantauPangan adalah **Agile Iterative Development**.  
*Alasan Pemilihan:*
1. Proyek ini melibatkan integrasi dengan API publik eksternal (Bapanas) yang format respon dan ketersediaannya dapat berubah sewaktu-waktu. Pendekatan iteratif memungkinkan tim memvalidasi layer integrasi data terlebih dahulu sebelum membangun antarmuka pengguna.
2. Prototipe website memerlukan eksplorasi visual antarmuka (tampilan kartu vs tabel, pemilihan skema warna KPI, interaktivitas modal) yang sangat bergantung pada evaluasi langsung pengguna.

### 3.3 Tahapan dan Iterasi Kerja Proyek
```
[Iterasi 1: Fondasi Data] ──> [Iterasi 2: Antarmuka & Visual] ──> [Iterasi 3: Penyempurnaan & Validasi]
  • Analisis skema API Bapanas   • Desain layout Flask Jinja2       • Pengujian 5 skenario (TC01-TC05)
  • Implementasi backend.py      • Integrasi Tailwind CSS           • Optimasi rendering instan
  • Pengujian fallback snapshot  • Grafik Chart.js & KPI Cards      • Penyusunan dokumentasi SRS
```
- **Iterasi 1 (Minggu 1):** Analisis masalah, riset endpoint API Bapanas, perumusan logika pemrosesan data di `backend.py`, dan pembuatan mekanisme snapshot offline.
- **Iterasi 2 (Minggu 2):** Pembuatan arsitektur server Flask di `app.py`, perancangan antarmuka visual responsif berbasis Tailwind CSS, pembuatan Chart.js visualisasi harga, dan dialog modal komoditas.
- **Iterasi 3 (Minggu 3):** Integrasi auto-refresh real-time 30 detik, pengujian regresi menyeluruh (6 skenario uji unit test), perbaikan port konflik macOS AirPlay (berpindah ke port 5050), dan finalisasi laporan akademik UTS.

---

## 4. SOAL 4 (C6) — SOFTWARE REQUIREMENTS SPECIFICATION (SRS) (Bobot: 20%)

### 4.1 Pendahuluan
- **Tujuan Dokumen:** Mendefinisikan spesifikasi kebutuhan teknis perangkat lunak *PantauPangan* sebagai acuan implementasi, verifikasi, dan pemeliharaan prototipe.
- **Ruang Lingkup Sistem:** Sistem adalah aplikasi web berbasis Python Flask yang mengambil, mengolah, dan menampilkan data harga bahan pangan pokok nasional dari API resmi pemerintah untuk tiga level rantai pasok (Produsen, Grosir, Konsumen).
- **Definisi dan Istilah:**
  - *Bapanas:* Badan Pangan Nasional Republik Indonesia.
  - *Graceful Degradation:* Kemampuan sistem untuk tetap beroperasi dengan fungsionalitas yang dikurangi (misal menyajikan data cadangan) saat komponen eksternal mengalami kendala.
  - *Debounce:* Teknik optimasi JavaScript untuk menunda eksekusi fungsi pencarian hingga pengguna berhenti mengetik.

### 4.2 Deskripsi Umum Sistem
- **Profil Pengguna:** Masyarakat umum, pedagang pasar, petani, dan analis kebijakan dengan latar belakang teknis beragam. Antarmuka harus intuitif tanpa memerlukan pelatihan khusus.
- **Lingkungan Operasi:** Berjalan pada platform Python 3.10+ dengan framework Flask di sisi server, serta dapat diakses melalui browser modern (Chrome, Safari, Firefox, Edge) di berbagai perangkat (desktop, tablet, mobile).
- **Batasan & Asumsi:** Sistem bergantung pada ketersediaan API publik Bapanas. Asumsi koneksi internet diasumsikan tersedia, namun sistem dilengkapi proteksi snapshot offline jika terjadi gangguan jaringan.

### 4.3 Spesifikasi Use Case dan Kriteria Penerimaan (Acceptance Criteria)

#### Use Case 1: UC-01 — Memantau Pergerakan Harga Pangan Real-time
- **Aktor:** Pengguna Umum / Analis Pangan.
- **Pra-kondisi:** Pengguna membuka URL aplikasi web (`http://127.0.0.1:5050/`).
- **Skenario Utama:**
  1. Pengguna mengakses halaman beranda.
  2. Sistem memuat dataset harga pangan secara real-time dan menampilkan indikator status "Bapanas API Live" berwarna hijau.
  3. Sistem menghitung dan menampilkan 5 kartu KPI metrik.
  4. Pengguna melihat perbandingan harga hari ini vs kemarin pada kartu komoditas dan grafik visual.
- **Kriteria Penerimaan (Acceptance Criteria):**
  - Data harga hari ini dan kemarin tertampil lengkap beserta satuan resminya (Rp/kg, Rp/liter).
  - Indikator tren warna akurat: merah untuk kenaikan harga (inflasi), hijau untuk penurunan harga (deflasi), dan abu-abu untuk harga stabil.
  - Jika koneksi API gagal, badge status berubah menjadi "Snapshot Mode (Offline)" berwarna kuning disertai keterangan peringatan yang jelas.

#### Use Case 2: UC-02 — Melakukan Pencarian dan Filter Tren Komoditas
- **Aktor:** Pedagang Pasar / Pembeli Rumah Tangga.
- **Pra-kondisi:** Dashboard telah selesai dimuat.
- **Skenario Utama:**
  1. Pengguna mengetikkan kata kunci (misal "cabai") pada kotak pencarian.
  2. Sistem secara instan menyaring daftar komoditas yang cocok tanpa me-refresh halaman.
  3. Pengguna memilih filter dropdown "Harga Naik (Inflasi)".
  4. Pengguna mengklik salah satu kartu untuk membuka jendela popup modal detail.
- **Kriteria Penerimaan (Acceptance Criteria):**
  - Respon pencarian muncul dalam waktu $< 200$ milidetik.
  - Jumlah komoditas yang ditampilkan sesuai dengan hasil filter.
  - Modal detail menampilkan selisih nominal Rp, persentase gap, dan rekomendasi wawasan pasar.

#### Use Case 3: UC-03 — Mengekspor Data Komoditas ke Format CSV
- **Aktor:** Analis Kebijakan / Mahasiswa Peneliti.
- **Pra-kondisi:** Pengguna telah menentukan level harga atau menerapkan filter tertentu.
- **Skenario Utama:**
  1. Pengguna mengklik tombol "Export CSV" pada bilah navigasi.
  2. Sistem menghasilkan berkas teks terstruktur CSV secara on-the-fly.
  3. Browser memicu dialog pengunduhan file berkas `pantau_pangan_*.csv`.
- **Kriteria Penerimaan (Acceptance Criteria):**
  - Berkas CSV memiliki header kolom yang jelas: ID, Komoditas, Satuan, Harga Hari Ini, Harga Kemarin, Selisih, Perubahan (%), Tren, Tingkat Pasar.
  - Seluruh baris data yang sedang difilter terunduh dengan lengkap dan dapat dibuka sempurna di aplikasi spreadsheet (Microsoft Excel / Google Sheets).

### 4.4 Rencana Verifikasi
Kebutuhan sistem diverifikasi melalui pengujian fungsional otomatis menggunakan modul `unittest` Python (`test_app.py`) serta pengujian antarmuka manual (*black-box testing*) pada berbagai skenario penggunaan.

---

## 5. SOAL 5 (C4) — IDENTIFIKASI DAN MITIGASI RISIKO AWAL (Bobot: 15%)

| No | Identifikasi Risiko | Kategori | Penyebab Potensial | Probabilitas | Dampak | Prioritas | Strategi Mitigasi Terencana |
|:--:|:---|:---:|:---|:---:|:---:|:---:|:---|
| **R-01** | API Bapanas mengalami *downtime* atau *timeout* | Eksternal / Data | Server pemerintah sibuk atau pemeliharaan database. | Sedang | Tinggi | **P-1 (Kritis)** | Menerapkan mekanisme *graceful degradation* dengan membaca berkas cadangan `bapanas_prices_snapshot.json` saat terjadi kegagalan jaringan. |
| **R-02** | Konflik port jaringan lokal (misal port 5000 pada macOS) | Teknis | macOS menggunakan port 5000 untuk layanan sistem bawaan *AirPlay Receiver* (*ControlCenter*). | Tinggi | Tinggi | **P-1 (Kritis)** | Mengonfigurasi port server ke `5050` pada `.env` dan `app.py` agar tidak terjadi tabrakan port (*AirTunes 403 Forbidden*). |
| **R-03** | Pembatasan kuota (*rate limiting*) oleh API eksternal | Eksternal / Teknis | Polling client yang terlalu sering mengirim HTTP request ke server Bapanas. | Sedang | Sedang | **P-2 (Tinggi)** | Mengimplementasikan *in-memory cache* pada backend dengan jeda waktu hidup (*Time-to-Live / TTL*) selama 30 detik. |
| **R-04** | Anomali tipe data (nilai string kosong, null, atau format float tidak terduga) | Data | Format data dari API Bapanas berubah pada salah satu komoditas baru. | Sedang | Sedang | **P-2 (Tinggi)** | Validasi ketat (*safe parsing*) pada fungsi `_parse_payload()` dengan *fallback default values* (0.0) sehingga tidak memicu *unhandled exception*. |
| **R-05** | Latensi rendering antarmuka saat data berjumlah besar | Usability / Performa | Manipulasi DOM langsung secara berlebihan saat pencarian teks dijalankan. | Rendah | Sedang | **P-3 (Sedang)** | Menerapkan fungsi *debounce* 150ms pada event listener input pencarian dan melakukan bootstrap server rendering awal. |

---

## 6. SOAL 6 (C3–C4) — IMPLEMENTASI PROTOTIPE, VALIDASI, DAN DOKUMENTASI (Bobot: 15%)

### 6.1 Implementasi Prototipe Website Flask
Prototipe telah diimplementasikan penuh menggunakan Python 3.15 dan Flask 3.1.3 dengan spesifikasi:
- **Halaman Utama & Navigasi:** Layout terstruktur dengan navigasi atas (`base.html`), hero section, pemilih level pasar dinamis (Produsen, Grosir, Konsumen), dan tautan dokumentasi.
- **Pemuatan Data Dinamis:** Data disajikan dalam dua mode visual: *Card Grid View* (kartu modern dengan gambar ikon komoditas resmi Bapanas) dan *Table View* (tabel data terstruktur).
- **Fitur Pengayaan:**
  1. *Real-time Polling:* Pengambilan data otomatis tiap 30 detik dengan opsi jeda (*pause/resume*).
  2. *Live Indicator:* Status koneksi visual dengan penanda timestamp waktu pembaruan.
  3. *Search & Filter:* Kotak pencarian responsif dan dropdown filter tren pergerakan harga.
  4. *Analytic KPIs & Charts:* 5 kartu metrik analitik dan 2 visualisasi grafik Chart.js.
  5. *Export CSV:* Tombol pengunduhan data langsung dari server.

### 6.2 Matriks Hasil Pengujian 5+ Skenario Uji (Validation Matrix)
Pengujian dieksekusi secara otomatis melalui berkas `test_app.py` dengan hasil sebagai berikut:

| ID Uji | Skenario Pengujian | Masukan / Aksi Uji | Hasil yang Diharapkan | Hasil Aktual | Status | Catatan / Tindakan |
|:---:|:---|:---|:---|:---|:---:|:---|
| **TC-01** | Pemuatan Halaman Utama & Navigasi | Mengakses rute `/`, `/tentang`, `/spesifikasi`, dan `/api/health` via HTTP GET | Halaman merespon dengan status HTTP 200 dan elemen navigasi termuat utuh | HTTP 200 OK pada seluruh rute | **LULUS (PASSED)** | Teks judul "PantauPangan" terverifikasi hadir pada payload HTML. |
| **TC-02** | Integrasi API Real-time Bapanas | Mengirim GET ke `/api/prices?level_id=1` | JSON response berstatus success, berisi array komoditas, metadata level, dan stats KPI | Status 200, format JSON valid dengan 14 komoditas | **LULUS (PASSED)** | Seluruh field wajib (`id`, `name`, `today`, `yesterday`, `change`, `direction`) terverifikasi. |
| **TC-03** | Fungsionalitas Pencarian Komoditas | Mengirim parameter pencarian `q=beras` ke endpoint `/api/prices` | Hanya komoditas yang mengandung kata "beras" yang dikembalikan | Seluruh data yang dikembalikan mengandung substring "beras" | **LULUS (PASSED)** | Penyaringan case-insensitive berfungsi sempurna. |
| **TC-04** | Penyaringan Tren & Pengurutan Data | Mengirim `trend=up` dan `sort=price_desc` ke `/api/prices` | Mengembalikan komoditas dengan arah naik dan diurutkan dari harga termahal | Item memiliki `direction='up'` dan tersusun terurut menurun | **LULUS (PASSED)** | Urutan harga diverifikasi secara algoritmik. |
| **TC-05** | Fungsionalitas Ekspor Berkas CSV | Mengakses endpoint `/api/export?level_id=1` | Mengunduh file teks CSV dengan header dan baris data komoditas lengkap | MIME type `text/csv` dengan header `Content-Disposition` terpasang | **LULUS (PASSED)** | Berkas berhasil dibuka dan diverifikasi integritas strukturnya. |
| **TC-06** | Ketahanan Offline / Fallback Snapshot | Mensimulasikan kegagalan jaringan eksternal (*Mock URLError*) | Sistem beralih ke data cadangan lokal tanpa memicu server error | `is_live=False`, data snapshot lokal berhasil disajikan dengan pesan warning | **LULUS (PASSED)** | Mekanisme *graceful degradation* terbukti 100% andal. |

---

## 7. KESIMPULAN DAN SARAN PENGEMBANGAN

### 7.1 Kesimpulan
1. Prototipe perangkat lunak **PantauPangan** berhasil dirancang dan diimplementasikan sesuai dengan seluruh ketentuan dan rubrik penilaian UTS Mata Kuliah Rekayasa Perangkat Lunak (IF119).
2. Integrasi real-time dengan API Badan Pangan Nasional terbukti efektif memberikan transparansi harga komoditas pangan harian bagi tiga tingkatan pasar (Produsen, Grosir, Konsumen).
3. Penerapan prinsip-prinsip RPL—mulai dari analisis stakeholder, elisitasi kebutuhan fungsional/non-fungsional, spesifikasi SRS, matriks mitigasi risiko, hingga verifikasi otomatis dengan 6 skenario uji—menghasilkan prototipe yang andal, berkinerja tinggi, dan tahan terhadap gangguan jaringan eksternal.

### 7.2 Keterbatasan & Saran Pengembangan
- **Keterbatasan:** Sistem saat ini baru mencakup rata-rata agregat nasional dan belum menyediakan rincian harga per kabupaten/kota karena keterbatasan payload API publik.
- **Saran Pengembangan Lanjutan:**
  1. Menambahkan modul *Machine Learning* untuk prediksi tren inflasi komoditas pada 7 hari ke depan (*Forecasting Time-Series*).
  2. Mengintegrasikan notifikasi otomatis via Bot Telegram / WhatsApp jika terjadi lonjakan harga ekstrem (>5%) pada komoditas pangan pokok tertentu.
