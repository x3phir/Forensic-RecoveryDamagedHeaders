# LAPORAN SUBMISSION MINGGU 3
## Sub-Riset: DF07 — Deteksi dan Recovery File dengan Damaged Header
**Mata Kuliah:** Riset Forensik Digital (2026/2027)  
**Kelompok:** Kelompok 7  
**Fokus Minggu 3:** Pembuatan Dataset Baseline, Manifest Hash SHA-256 Ground Truth, dan Pengujian Awal (Pilot Study 3–5 Kasus)

---

### DAFTAR ISI DOKUMEN
1. **Ringkasan Eksekutif Minggu 3**
2. **Spesifikasi Pembuatan Dataset Baseline (45 Citra Sintetis)**
3. **Manifes Hash Kriptografis Baseline (Ground Truth Manifest)**
4. **Metodologi Injeksi Korupsi & Manifes Kerusakan Header**
5. **Hasil Pilot Study (Pengujian Awal 5 Kasus Sampel)**
6. **Temuan Awal (*Preliminary Insights*) & Evaluasi Kesiapan Eksperimen Penuh**
7. **Lampiran: Log Verifikasi Hash & Prosedur Chain of Custody**

---

## 1. Ringkasan Eksekutif Minggu 3

Pada tahapan Minggu 3, fokus utama adalah merealisasikan rancangan eksperimen dari Minggu 2 ke dalam bentuk fisik berkas digital yang terverifikasi secara forensik:
1. **Pembuatan Dataset Baseline:** Berhasil men-generate **45 file citra sintetis** beresolusi 64×64 piksel (15 JPEG, 15 PNG, 15 BMP) secara deterministik menggunakan script generator beralgoritma *fixed random seed*.
2. **Pencatatan Ground Truth:** Seluruh atribut fisik (nama, dimensi, ukuran biner, nilai hash SHA-256, dan 64 byte awal dalam format heksadesimal) telah terekam ke dalam `02_GROUND_TRUTH/source_manifest.csv`. Berkas baseline disimpan berstatus *read-only* (kebijakan *immutability*).
3. **Pelaksanaan Pilot Study:** Telah dilakukan uji coba awal (*pilot test*) pada **5 kasus sampel** lintas format dan level korupsi untuk memvalidasi alur kerja deteksi signature (`file`/libmagic), image parser (`Pillow`), dan prosedur perbaikan header ground truth.

---

## 2. Spesifikasi Pembuatan Dataset Baseline

Dataset tidak diunduh dari internet secara acak, melainkan digenerate secara sintetis menggunakan modul Python `Pillow` dan `random` dengan seed yang terkontrol (`7000 + base + i`):
* **JPEG (15 file: `JPEG_01.jpg` – `JPEG_15.jpg`):** Format RGB, kompresi lossy standar (quality=90), magic signature awal `FF D8 FF E0`.
* **PNG (15 file: `PNG_01.png` – `PNG_15.png`):** Format RGB lossless, 8-byte chunk signature `89 50 4E 47 0D 0A 1A 0A`.
* **BMP (15 file: `BMP_01.bmp` – `BMP_15.bmp`):** Format bitmap uncompressed RGB 24-bit, 2-byte signature `42 4D` (`BM`).

Setiap citra sintetis diinjeksi dengan watermark visual teks kode kasus (cth: `DF07-JPEG-01`) dan 20 garis vektor acak terdistribusi agar memiliki entropi payload yang unik dan realistis.

---

## 3. Manifes Hash Kriptografis Baseline (Ground Truth Manifest)

Berikut adalah tabel representatif data ground truth baseline yang tersimpan pada direktori `02_GROUND_TRUTH/source_manifest.csv`:

| Filename | Format | Dimensi | Ukuran (Bytes) | Nilai Hash SHA-256 | Header Pertama (First 16 Bytes Hex) |
|---|:---:|:---:|:---:|---|---|
| `JPEG_01.jpg` | JPEG | 64×64 | 1.224 | `e845ea5e686d2b5548f61708b316443e075426ba480ccd2b265f3ede46325341` | `ffd8ffe000104a464946000101000001` |
| `JPEG_02.jpg` | JPEG | 64×64 | 1.462 | `384df11bb552f2ff7ca502ab28a6efa70fa3a584bd11486c610db4321b9888ef` | `ffd8ffe000104a464946000101000001` |
| `JPEG_03.jpg` | JPEG | 64×64 | 1.184 | `1a0dbc00e79c51ef921ea6f42e6fc8070138d89a1cb7e150ccc095aa2a74df9d` | `ffd8ffe000104a464946000101000001` |
| `PNG_01.png` | PNG | 64×64 | 350 | `b382e6faae537db653a3d920d6f0d4fc3c7c82d3234848dd4aa3f82ace16fe55` | `89504e470d0a1a0a0000000d49484452` |
| `PNG_02.png` | PNG | 64×64 | 214 | `1324d1bf798dfda3dbebcd933a054a650fd56596bb57177a4579d2dd8082dc77` | `89504e470d0a1a0a0000000d49484452` |
| `PNG_03.png` | PNG | 64×64 | 223 | `4d846719d7d5d1af6b1b438308a8416e52cde895cbef060c718ba09c4bb82d84` | `89504e470d0a1a0a0000000d49484452` |
| `BMP_01.bmp` | BMP | 64×64 | 12.342 | `fc6443477d5e88e2874f1ebc022da39313494b37e40ce8fe3cdd21804709feb1` | `424d3630000000000000360000002800` |
| `BMP_02.bmp` | BMP | 64×64 | 12.342 | `3b3f8a12d886ceaeadbe969afdadb4c7750823fa6333dc42ec72ede248abcbd0` | `424d3630000000000000360000002800` |
| `BMP_03.bmp` | BMP | 64×64 | 12.342 | `3a958ae485d3d9ffe39789b58fa3d3b251dcb8a767db9c29c2d992a3b65c7a4d` | `424d3630000000000000360000002800` |

*(Catatan: Keseluruhan 45 baris hash lengkap tersedia di berkas `02_GROUND_TRUTH/source_manifest.csv`).*

---

## 4. Metodologi Injeksi Korupsi & Manifes Kerusakan Header

Setiap file di-generate salinan kerjanya pada direktori `03_CORRUPTED/` dengan skema subdirektori level (`L01` s.d. `L32`).
Aturan injeksi:
* Menimpa byte awal sebanyak $N$ byte pada **offset 0** dengan nilai heksadesimal `0x00`.
* Menghitung nilai hash baru dari file korup untuk memastikan modifikasi biner telah terjadi secara deterministik dan terlacak.
* Seluruh byte asli yang ditimpa dicatat pada `02_GROUND_TRUTH/corruption_manifest.csv`.

---

## 5. Hasil Pilot Study (Pengujian Awal 5 Kasus Sampel)

Untuk menguji kehandalan protokol sebelum eksekusi massal (270 kasus), dipilih **5 kasus sampel pilot** yang mewakili variasi format dan rentang tingkat kerusakan:

1. **Kasus 1:** `JPEG_01.jpg` pada level **L01** (1 byte rusak pada offset 0: `FF` $\rightarrow$ `00`).
2. **Kasus 2:** `JPEG_02.jpg` pada level **L08** (8 byte rusak pada offset 0: JFIF header hilang).
3. **Kasus 3:** `PNG_01.png` pada level **L01** (1 byte rusak: magic byte `89` $\rightarrow$ `00`).
4. **Kasus 4:** `PNG_02.png` pada level **L16** (16 byte rusak: magic byte + awal IHDR chunk hilang).
5. **Kasus 5:** `BMP_01.bmp` pada level **L02** (2 byte rusak: `BM` $\rightarrow$ `00 00`).

### 5.1 Matriks Evaluasi Hasil Pilot Study

| Kasus Pilot | Target Evaluasi | SHA-256 Corrupted | Hasil Deteksi Signature (`file`/libmagic) | Hasil Parser (`Pillow`) | Hasil Prosedur Repair (Ground Truth) | SHA-256 Match Pasca Repair? |
|---|:---:|---|:---:|:---:|:---:|:---:|
| **Pilot 1** | `JPEG_01` (L01: 1-byte) | `fce71acb6e...` | **GAGAL** (`application/octet-stream` / `data`) | **GAGAL** (`UnidentifiedImageError`) | **BERHASIL** (Dapat dibuka & dirender) | **YA (100% Cocok)** (`e845ea5e68...`) |
| **Pilot 2** | `JPEG_02` (L08: 8-byte) | `3462ef8c9c...` | **GAGAL** (`application/octet-stream` / `data`) | **GAGAL** (`UnidentifiedImageError`) | **BERHASIL** (Dapat dibuka & dirender) | **YA (100% Cocok)** (`384df11bb5...`) |
| **Pilot 3** | `PNG_01` (L01: 1-byte) | `842030156d...` | **GAGAL** (`application/octet-stream` / `data`) | **GAGAL** (`UnidentifiedImageError`) | **BERHASIL** (Dapat dibuka & dirender) | **YA (100% Cocok)** (`b382e6faae...`) |
| **Pilot 4** | `PNG_02` (L16: 16-byte)| `66501a96fc...` | **GAGAL** (`application/octet-stream` / `data`) | **GAGAL** (`UnidentifiedImageError`) | **BERHASIL** (Dapat dibuka & dirender) | **YA (100% Cocok)** (`1324d1bf79...`) |
| **Pilot 5** | `BMP_01` (L02: 2-byte) | `d69f6b29d3...` | **GAGAL** (`application/octet-stream` / `data`) | **GAGAL** (`UnidentifiedImageError`) | **BERHASIL** (Dapat dibuka & dirender) | **YA (100% Cocok)** (`fc6443477d...`) |

---

## 6. Temuan Awal (*Preliminary Insights*) & Kesiapan Eksekusi Penuh

Dari hasil *pilot study* 5 kasus sampel di atas, diperoleh temuan kritis:
1. **Kegagalan Instan pada 1-Byte Corruption:** Baik tool signature (`file`) maupun parser citra (`Pillow`) langsung mengalami kegagalan total bahkan saat baru 1 byte pertama (`offset 0`) yang ditimpa menjadi `0x00`. Hal ini menjawab indikasi awal RQ1 bahwa ambang batas toleransi kegagalan (*failure threshold*) pada offset 0 adalah **1 byte**.
2. **Determinisme dan Presisi Repair:** Prosedur substitusi byte awal dengan ground truth terbukti mengembalikan nilai biner file secara eksak, dibuktikan dengan nilai hash SHA-256 yang kembali 100% identik dengan baseline dan gambar dapat dibuka kembali secara sempurna.
3. **Kesiapan Pipeline:** Seluruh script otomatisasi (`generate_sources.py`, `make_corruption.py`, `detect_file_magic.py`, `check_pillow.py`, dan `repair_headers.py`) berfungsi stabil tanpa runtime error yang merusak data.

---

## 7. Lampiran: Log Verifikasi Hash & Chain of Custody

Contoh verifikasi hash integritas menggunakan PowerShell:
```powershell
PS C:\harr\Semester5\Digital Forensic\DF07_KELOMPOK07> Get-FileHash .\01_SOURCE\JPEG_01.jpg -Algorithm SHA256

Algorithm       Hash                                                               Path
---------       ----                                                               ----
SHA256          E845EA5E686D2B5548F61708B316443E075426BA480CCD2B265F3EDE46325341   ...\01_SOURCE\JPEG_01.jpg
```
Nilai hash di atas terbukti konsisten dan identik dengan catatan di `02_GROUND_TRUTH/source_manifest.csv`. Protokol *chain of custody* siap dilanjutkan ke tahap eksperimen massal (Minggu 4 s.d. Minggu 6).
