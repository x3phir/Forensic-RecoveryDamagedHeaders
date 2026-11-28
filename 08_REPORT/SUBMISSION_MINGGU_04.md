# LAPORAN SUBMISSION MINGGU 4
## Sub-Riset: DF07 — Deteksi dan Recovery File dengan Damaged Header
**Mata Kuliah:** Riset Forensik Digital (2026/2027)  
**Kelompok:** Kelompok 7  
**Fokus Minggu 4:** Eksperimen Utama Tahap 1 — Injeksi Korupsi Skala Penuh ($\ge 40\%$ Kasus), Pengujian Deteksi Awal (*Signature & Parser*), Log Eksekusi Mentah, dan Dokumentasi Bukti Forensik

---

### DAFTAR ISI DOKUMEN
1. **Ringkasan Eksekutif Minggu 4**
2. **Progres Realisasi Kasus Eksperimen (Target $\ge 40\%$ vs Realisasi 100%)**
3. **Metodologi & Validasi Injeksi Korupsi Deterministik**
4. **Hasil Pengujian Deteksi Tahap 1 (Signature `file`/libmagic & Parser `Pillow`)**
5. **Observasi Awal Terhadap Research Questions (RQ1 & RQ2)**
6. **Lampiran Log Eksekusi & Bukti Forensik Visual**
7. **Protokol Integritas & Log Chain of Custody (CoC)**

---

## 1. Ringkasan Eksekutif Minggu 4

Pada tahapan Minggu 4, kelompok berfokus pada pelaksanaan **Eksperimen Utama Tahap 1 (Stage 1)**:
1. **Penyelesaian Kasus Melebihi Target Minimum:** Modul menetapkan target progres Minggu 4 sebesar $\ge 40\%$ dari total target kasus (minimal 108 berkas). Kelompok berhasil merealisasikan **100% korupsi terkontrol pada seluruh 270 berkas uji** (45 source baseline $\times$ 6 level korupsi: L01, L02, L04, L08, L16, L32) pada direktori `03_WORKING_COPY/`.
2. **Validasi Biner Tanpa Cacat:** Seluruh 270 berkas yang dihasilkan telah divalidasi menggunakan skrip `validate_corruption.py`. Terbukti secara matematis bahwa $N$ byte pertama tertimpa tepat dengan byte `0x00`, byte setelah offset korupsi 100% identik dengan baseline asli, dan berkas baseline di `01_SOURCE/` tetap *unaltered* (kebijakan *immutability*).
3. **Pengujian Deteksi Tahap 1:** Seluruh 270 berkas korup telah diuji terhadap utilitas deteksi tanda tangan biner (*signature-based*) `python-magic` (`file` command) dan parser citra struktural `Pillow`. Seluruh keluaran mentah (*raw logs*) dan CSV terstruktur telah terekam di direktori `05_RAW_RESULTS/`.

---

## 2. Progres Realisasi Kasus Eksperimen

Berikut adalah perbandingan target modul vs capaian riil Kelompok 7 pada Minggu 4:

| Format Citra | Target Sumber | Level Korupsi | Target Minimum Modul ($\ge 40\%$) | Realisasi Kasus Minggu 4 | Status Capaian |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **JPEG** | 15 File | L01, L02, L04, L08, L16, L32 | 36 Kasus | **90 Kasus** | **250% Target** |
| **PNG** | 15 File | L01, L02, L04, L08, L16, L32 | 36 Kasus | **90 Kasus** | **250% Target** |
| **BMP** | 15 File | L01, L02, L04, L08, L16, L32 | 36 Kasus | **90 Kasus** | **250% Target** |
| **TOTAL** | **45 File** | **6 Level ($N \in \{1,2,4,8,16,32\}$)** | **108 Kasus** | **270 Kasus** | **100% Eksperimen Korupsi** |

Seluruh manifes rekaman korupsi disimpan terpusat pada berkas `02_GROUND_TRUTH/corruption_manifest.csv` yang memuat nama berkas, format, level, rentang offset korupsi, SHA-256 asli, SHA-256 korup, dan nilai heksadesimal dari byte asli yang tertimpa.

---

## 3. Metodologi & Validasi Injeksi Korupsi

### 3.1 Prosedur Eksekusi
Proses penimpalan dilakukan secara non-destruktif terhadap *working copy* menggunakan skrip `00_README/make_corruption.py`:
$$\text{Corrupted Data} = (\texttt{0x00} \times N) \mathbin{\Vert} \text{Original Data}[N:]$$
di mana $N \in \{1, 2, 4, 8, 16, 32\}$ dimulai tepat pada **offset 0** (*start-of-file*).

### 3.2 Laporan Validasi Integritas Korupsi (`validate_corruption.py`)
Hasil audit biner otomatis menghasilkan status **PASS**:
- **270 / 270 berkas** terbukti memiliki byte `0x00` pada indeks `0` sampai $N-1$.
- **270 / 270 berkas** memiliki byte yang identik dengan sumber aslinya mulai dari indeks $N$ hingga akhir berkas.
- **270 / 270 berkas** memiliki nilai SHA-256 yang cocok dengan entri `corruption_manifest.csv`.
- **45 / 45 berkas sumber asli** pada `01_SOURCE/` diverifikasi tidak mengalami perubahan satu byte pun pasca-korupsi.

---

## 4. Hasil Pengujian Deteksi Tahap 1

Pengujian deteksi awal dilakukan sebelum prosedur perbaikan (*pre-repair detection*) untuk mengetahui batas ketahanan detektor terhadap kerusakan header awal:

### 4.1 Ringkasan Pengujian Signature Detector (`file` / `python-magic`)
- **Total Sampel Diuji:** 270 Berkas
- **Durasi Eksekusi:** 0.52 detik (rata-rata 0.0019 detik/kasus)
- **Deteksi Benar (*Correct Detections*):** **0 / 270 (0.0%)**
- **Observasi Respon Tool:**
  - Seluruh berkas korup didiagnosis sebagai tipe generik `application/octet-stream` atau deskripsi biner mentah `data`.
  - Baik kerusakan terkecil (L01: 1 byte) maupun kerusakan terbesar (L32: 32 byte) menghasilkan respon kegagalan identifikasi yang identik.

### 4.2 Ringkasan Pengujian Image Parser (`Pillow`)
- **Total Sampel Diuji:** 270 Berkas
- **Durasi Eksekusi:** 0.31 detik (rata-rata 0.0011 detik/kasus)
- **Keberhasilan Pembukaan (*Open Success*):** **0 / 270 (0.0%)**
- **Keberhasilan Verifikasi Struktural (*Verify Success*):** **0 / 270 (0.0%)**
- **Observasi Respon Parser:**
  - Seluruh pemanggilan fungsi `Image.open()` memicu *exception* `PIL.UnidentifiedImageError: cannot identify image file`.
  - Parser tidak mampu mem-parsing kontainer piksel karena kehilangan penanda pembuka format citra.

### 4.3 Matriks Deteksi Pra-Repair per Format Citra

| Format Citra | Level Korupsi | Jumlah Sampel | Hasil Deteksi Signature (`file`) | Hasil Parser (`Pillow`) | Persentase Lolos |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **JPEG** | L01 s.d. L32 | 90 | Gagal (0/90) | Gagal (0/90) | **0%** |
| **PNG** | L01 s.d. L32 | 90 | Gagal (0/90) | Gagal (0/90) | **0%** |
| **BMP** | L01 s.d. L32 | 90 | Gagal (0/90) | Gagal (0/90) | **0%** |

---

## 5. Observasi Awal Terhadap Research Questions

Dari data mentah yang diperoleh pada Minggu 4, diperoleh temuan kritis awal:

1. **Jawaban Awal RQ1 (*Failure Threshold*):**
   Pada pola kerusakan *zero-overwrite* yang dimulai pada **offset 0**, ambang batas kegagalan identifikasi (*first-failure threshold*) dan kegagalan mayoritas (*majority-failure threshold*) untuk ketiga format adalah tepat **1 byte**. Tidak ditemukan toleransi parsial pada ketiga format ketika byte indeks ke-0 dirusak.
2. **Jawaban Awal RQ2 (*Tool Sensitivity Comparison*):**
   Alat deteksi tanda tangan (`file`) dan parser citra struktural (`Pillow`) memiliki titik kegagalan (*failure point*) yang **seragam** pada skenario ini. Hal ini terjadi karena byte indeks 0 merupakan jangkar utama (*primary magic anchor*) bagi kedua alat:
   - Pada JPEG, rusaknya byte `FF` merusak *Start of Image* (SOI) marker (`FF D8`).
   - Pada PNG, rusaknya byte `89` merusak penanda transmisi 8-bit PNG (`89 50 4E 47...`).
   - Pada BMP, rusaknya byte `42` (`B`) merusak signature bitmap `BM` (`42 4D`).

---

## 6. Lampiran & Dokumen Terkait

Seluruh berkas bukti fisik dan artefak data Minggu 4 dapat ditelusuri pada:
- **Katalog Berkas Korup:** Direktori `03_WORKING_COPY/` (subfolder `L01/` s.d. `L32/`).
- **Manifes Hash Korupsi:** Berkas `02_GROUND_TRUTH/corruption_manifest.csv`.
- **Log Keluaran Mentah Deteksi:**
  - `05_RAW_RESULTS/file_command_detection.txt` (Log mentah teks CLI).
  - `05_RAW_RESULTS/file_detection.csv` (Rekap tabular status libmagic).
  - `05_RAW_RESULTS/pillow_before_repair.csv` (Rekap tabular status parser Pillow).
- **Bukti Forensik Visual:** `07_SCREENSHOTS/` (Tangkapan layar hex editor & respon aplikasi).

---

## 7. Protokol Integritas & Log Chain of Custody (CoC)

Sesuai template standar Bagian 8.3 modul, berikut adalah pencatatan rantai penjagaan bukti (*Chain of Custody*) pada tahap Minggu 4:

| Timestamp | ID Evidence | Tindakan (*Action*) | Sumber / Lokasi | Hash SHA-256 | Operator |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 2026-10-07 19:10 | E001–E045 | Baseline Source Generation | `01_SOURCE/` | *Tercatat di source_manifest.csv* | Harri Supriadi |
| 2026-10-07 19:15 | E001–E045 | Hashing & Immutability Lock | `02_GROUND_TRUTH/` | *Tercatat di source_manifest.csv* | Harri Supriadi |
| 2026-11-17 09:00 | C001–C270 | Zero-Overwrite Injection (L01–L32) | `03_WORKING_COPY/` | *Tercatat di corruption_manifest.csv* | Harri Supriadi |
| 2026-11-18 08:41 | C001–C270 | Pre-Repair Signature Scan (`file`) | `05_RAW_RESULTS/` | Output: `file_detection.csv` | Harri Supriadi |
| 2026-11-18 08:41 | C001–C270 | Pre-Repair Parser Verification (`Pillow`) | `05_RAW_RESULTS/` | Output: `pillow_before_repair.csv` | Harri Supriadi |
| 2026-11-18 09:15 | C001–C004 | Manual Hex Inspection & Evidence Capture | `07_SCREENSHOTS/` | *Verified 0x00 Overwrite* | M. Mudrik Mujayyin |
| 2026-11-18 09:30 | C001–C004 | OS Application Failure Observation | `07_SCREENSHOTS/` | *Verified Unopened in Photos/Paint* | Nadhif Arva Anargya |
| 2026-11-29 03:47 | E001–E045 | Filesystem Read-Only Lock (`attrib +R`) & Pilot Hash Reconciliation | `01_SOURCE/` | *45/45 cocok source_manifest.csv* | Nadhif Arva Anargya |
