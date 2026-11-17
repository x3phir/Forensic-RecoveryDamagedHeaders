# LAPORAN SUBMISSION MINGGU 2
## Sub-Riset: DF07 — Deteksi dan Recovery File dengan Damaged Header
**Mata Kuliah:** Riset Forensik Digital (2026/2027)  
**Kelompok:** Kelompok 7  
**Fokus Minggu 2:** Desain Eksperimen, Ground Truth Specification, Data Dictionary, dan Uji Coba Instalasi Tools

---

### DAFTAR ISI DOKUMEN
1. **Ringkasan Eksekutif & Posisi Sub-Riset**
2. **Research Questions & Hipotesis Operasional**
3. **Experimental Matrix (Matriks Eksperimen Lengkap)**
4. **Spesifikasi Ground Truth & Aturan Korupsi Header**
5. **Data Dictionary (Kamus Data Master CSV)**
6. **Laporan Uji Instalasi Tools & Lingkungan Eksekusi (Environment Verification)**
7. **Protokol Integritas & Chain of Custody**

---

## 1. Ringkasan Eksekutif & Posisi Sub-Riset

Sub-riset **DF07** bertujuan untuk mengevaluasi ketahanan alat forensik digital berbasis tanda tangan (*signature-based*) dan parser citra struktural (*image parser*) terhadap kerusakan header bertingkat pada file citra (JPEG, PNG, dan BMP). Selain itu, eksperimen ini menguji tingkat efektivitas rekonstruksi header secara deterministik menggunakan *ground truth* yang telah dipreservasi sebelumnya.

Eksperimen dirancang dengan prinsip utama:
1. **Kontrol Penuh Ground Truth:** Karakteristik dan nilai byte awal diketahui secara pasti sebelum pengujian.
2. **Korupsi Terkontrol & Deterministik:** Korupsi dilakukan dengan menimpa byte awal secara berurutan menggunakan nilai konstan `0x00`.
3. **Preservasi Baseline:** File asli (*source baseline*) bersifat *immutable* (read-only) dan dicatat nilai hash kriptografisnya (SHA-256).

---

## 2. Research Questions & Hipotesis Operasional

* **RQ1:** Pada tingkat kerusakan header berapa JPEG, PNG, dan BMP mulai gagal diidentifikasi oleh signature-based tool atau gagal dibuka oleh image parser?
* **RQ2:** Apakah signature-based tool (`file`/libmagic, PhotoRec) dan image parser (`Pillow`) memiliki *failure threshold* yang berbeda pada pola kerusakan header yang sama?
* **RQ3:** Seberapa efektif prosedur perbaikan (*transparent header repair*) ketika nilai byte asli dari *ground truth* disubstitusikan kembali ke file yang rusak?

---

## 3. Experimental Matrix (Matriks Eksperimen)

Eksperimen menggunakan matriks faktorial penuh antara format file dan tingkat korupsi byte:

### 3.1 Parameter Variabel
* **Variabel Independen (Faktor 1):** Format file citra (3 format: JPEG, PNG, BMP).
* **Variabel Independen (Faktor 2):** Tingkat kerusakan header pada offset 0 (6 level: 1, 2, 4, 8, 16, 32 byte).
* **Variabel Dependen:** Status identifikasi signature, status parsing citra, status pemulihan fungsional, dan kecocokan hash (SHA-256).
* **Replikasi Pengukuran:** 3 kali iterasi independen (`R1`, `R2`, `R3`) per kondisi untuk validitas durasi runtime dan stabilitas deterministik.

### 3.2 Tabel Matriks Eksperimen

| ID Skenario | Format Citra | Jumlah Sampel Baseline | Level Korupsi (Offset 0) | Nilai Timpa | Jumlah File Korup | Jumlah Evaluasi (Tool × Run) |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `EXP-JPG-L01` | JPEG | 15 file | 1 byte (`0x00`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-JPG-L02` | JPEG | 15 file | 2 bytes (`0x00-0x01`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-JPG-L04` | JPEG | 15 file | 4 bytes (`0x00-0x03`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-JPG-L08` | JPEG | 15 file | 8 bytes (`0x00-0x07`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-JPG-L16` | JPEG | 15 file | 16 bytes (`0x00-0x0F`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-JPG-L32` | JPEG | 15 file | 32 bytes (`0x00-0x1F`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-PNG-L01` | PNG | 15 file | 1 byte (`0x00`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-PNG-L02` | PNG | 15 file | 2 bytes (`0x00-0x01`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-PNG-L04` | PNG | 15 file | 4 bytes (`0x00-0x03`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-PNG-L08` | PNG | 15 file | 8 bytes (`0x00-0x07`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-PNG-L16` | PNG | 15 file | 16 bytes (`0x00-0x0F`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-PNG-L32` | PNG | 15 file | 32 bytes (`0x00-0x1F`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-BMP-L01` | BMP | 15 file | 1 byte (`0x00`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-BMP-L02` | BMP | 15 file | 2 bytes (`0x00-0x01`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-BMP-L04` | BMP | 15 file | 4 bytes (`0x00-0x03`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-BMP-L08` | BMP | 15 file | 8 bytes (`0x00-0x07`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-BMP-L16` | BMP | 15 file | 16 bytes (`0x00-0x0F`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| `EXP-BMP-L32` | BMP | 15 file | 32 bytes (`0x00-0x1F`) | `0x00` | 15 | 15 × 2 tool × 3 run = 90 |
| **TOTAL** | **3 Format** | **45 Source Files** | **6 Level Kerusakan** | — | **270 File Korup** | **1.620 Pengujian Data** |

---

## 4. Spesifikasi Ground Truth & Aturan Korupsi

### 4.1 Definisi Ground Truth Citra
Setiap file baseline sintetis memiliki struktur byte standar pada offset awal yang dipreservasi ke dalam file manifes `source_manifest.csv`:
* **JPEG:** Memiliki magic bytes `FF D8 FF E0` (JFIF) atau `FF D8 FF E1` (Exif).
* **PNG:** Memiliki 8-byte magic header `89 50 4E 47 0D 0A 1A 0A`.
* **BMP:** Memiliki 2-byte magic header `42 4D` (`BM`) diikuti ukuran file pada byte 2–5.

### 4.2 Prosedur Korupsi Terkontrol
1. Source file asli dibaca sebagai buffer biner tanpa modifikasi langsung.
2. Dibuat salinan file kerja (*working copy*) pada direktori `03_CORRUPTED/L<level>/`.
3. Byte sebanyak $N$ mulai dari indeks `0` digantikan menjadi byte `0x00`.
4. Nilai byte asli yang tertimpa dicatat pada `corruption_manifest.csv` bersama nilai hash SHA-256 sebelum dan sesudah korupsi.

---

## 5. Data Dictionary (Kamus Data CSV)

File hasil eksperimen agregat (`master_results.csv`) disusun mengikuti struktur kamus data standar berikut tanpa *merged cell*:

| Nama Kolom | Tipe Data | Nilai yang Diizinkan | Deskripsi Operasional |
|---|:---:|---|---|
| `student_id` | String | `DF07` | Kode identitas sub-riset kelompok. |
| `case_id` | String | Format: `DF07-[FMT]-[ID]-L[LV]-[RUN]-[TOOL]` | Pengidentifikasi unik setiap unit pengujian (misal: `DF07-JPEG-01-L04-R1-file`). |
| `scenario` | String | `header_corruption` | Kategori skenario kerusakan yang diuji. |
| `source_id` | String | `01` s.d. `15` | Nomor indeks file sumber ground truth. |
| `file_type` | String | `JPEG`, `PNG`, `BMP` | Format ground truth file yang diuji. |
| `corruption_bytes`| Integer| `1`, `2`, `4`, `8`, `16`, `32` | Jumlah byte yang ditimpa dengan nilai `0x00`. |
| `corruption_offset`| Integer| `0` | Offset awal titik injeksi kerusakan byte. |
| `tool` | String | `python-magic (file)`, `Pillow` | Nama perangkat lunak uji yang mengevaluasi file. |
| `evidence_type` | String | `signature`, `parser` | Klasifikasi metodologi evaluasi tool. |
| `ground_truth_id` | String | Nama file asli (cth: `JPEG_01.jpg`) | Referensi file sumber tak termodifikasi. |
| `ground_truth` | String | `JPEG`, `PNG`, `BMP` | Label kebenaran dasar format file. |
| `identified_type` | String | MIME type / string format / `UNKNOWN` | Hasil pendeteksian aktual yang dilaporkan tool. |
| `detected` | Integer | `1` atau `0` | `1` jika `identified_type` sesuai `ground_truth`, `0` jika salah/unknown. |
| `opens_before` | String | `1`, `0`, atau `NA` | Kemampuan parser membuka file korup (`1`: berhasil, `0`: exception/gagal, `NA`: jika tool adalah signature). |
| `repair_attempted`| Integer| `1` atau `0` | `1` jika file dilakukan prosedur perbaikan header ground truth. |
| `opens_after` | String | `1`, `0`, atau `NA` | Kemampuan parser membuka file setelah proses perbaikan selesai. |
| `hash_after_repair_match` | Integer | `1` atau `0` | `1` jika SHA-256 file repaired sama persis dengan baseline source; `0` jika beda. |
| `runtime_sec` | Float | Nilai floating point $\ge 0.0$ | Durasi komputasi yang diukur dengan `time.perf_counter()`. |
| `notes` | String | Teks bebas | Keterangan tambahan atau galat eksekusi (cth: pesan exception). |

---

## 6. Laporan Uji Instalasi Tools (Environment Verification)

Pengujian instalasi telah dilakukan secara komprehensif pada sistem host untuk memastikan seluruh dependensi perangkat lunak siap menjalankan eksperimen.

### 6.1 Spesifikasi Host & Runtime
* **Sistem Operasi:** Microsoft Windows 11 Home (Build 10.0.26200, AMD64)
* **Python Runtime:** Python 3.11.9 (`C:\Users\Harri Supriadi\AppData\Local\Programs\Python\Python311\python.exe`)
* **Package Manager:** pip 25.2

### 6.2 Status Verifikasi Library & Utilities

| Komponen / Perangkat Lunak | Versi Terpasang | Peran dalam Eksperimen | Hasil Uji Coba |
|---|:---:|---|:---:|
| **Pillow** | `11.3.0` | Image parser & verifikator integritas struktur citra (`Image.open`, `verify`). | **BERHASIL (OK)** |
| **python-magic-bin** | `0.4.14` | Wrapper library libmagic untuk deteksi signature / MIME type otomatis di Windows. | **BERHASIL (OK)** |
| **pandas** | `3.0.3` | Pengolahan data matriks eksperimen dan output CSV. | **BERHASIL (OK)** |
| **matplotlib** | `3.11.0` | Pembuatan grafik evaluasi dan visualisasi threshold. | **BERHASIL (OK)** |
| **file (libmagic CLI)** | `5.46` | Binary utilitas identifikasi tipe berkas via MSYS2 / Git Bash. | **BERHASIL (OK)** |
| **xxd** | `2024-12-07` | Inspeksi heksadesimal representasi byte header. | **BERHASIL (OK)** |
| **PhotoRec / TestDisk** | `7.2` | Signature-based carving tool (tersedia biner di `04_DETECTION/testdisk-7.2`). | **TERPASANG** |

---

## 7. Protokol Integritas & Chain of Custody

1. **Prinsip Immutability:** Direktori `01_SOURCE/` berstatus read-only segera setelah hash SHA-256 pertama dicatat. Segala bentuk eksperimen hanya mengeksekusi duplikat berkas di direktori `03_CORRUPTED/` dan `05_REPAIRED/`.
2. **Keterlacakan Data (Traceability):** Setiap baris hasil uji terikat langsung dengan `ground_truth_id` dan hash awal yang tercantum di `02_GROUND_TRUTH/source_manifest.csv`.
3. **Pencatatan Tanpa Sensor:** Seluruh hasil eksekusi (baik *Success*, *Exception*, maupun *Failure*) tetap dicatat secara lengkap pada *raw results* tanpa penghapusan run yang gagal.
