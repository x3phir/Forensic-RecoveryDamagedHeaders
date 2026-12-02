# LAPORAN SUBMISSION MINGGU 5
## Sub-Riset: DF07 - Deteksi dan Recovery File dengan Damaged Header
**Mata Kuliah:** Riset Forensik Digital (2026/2027)  
**Kelompok:** Kelompok 7 (Harri Supriadi, Mohammad Mudrik Mujayyin, Nadhif Arva Anargya)  
**Fokus Minggu 5:** Eksperimen Utama Tahap 2 (>=75% target kasus selesai + raw CSV), Transparent Header Repair Berbasis Ground Truth, Validasi Ulang (`file` & `Pillow`), serta Issue Log

---

### DAFTAR ISI DOKUMEN
1. **Ringkasan Eksekutif Minggu 5**
2. **Progres Target Minggu 5**
3. **Prosedur Transparent Header Repair (`00_README/repair_headers.py`)**
4. **Hasil Validasi Sebelum vs Sesudah Repair (`00_README/validate_repair.py`)**
5. **Observasi Awal RQ3 & Issue Log**
6. **Daftar Artefak Output Minggu 5**
7. **Protokol Integritas & Log Chain of Custody (CoC)**

---

## 1. Ringkasan Eksekutif Minggu 5

Pada tahapan Minggu ke-5, Kelompok 7 melaksanakan **Eksperimen Utama Tahap 2** sesuai alur Langkah 5 dan Langkah 6 modul:
1. **Transparent Header Repair (100% dari 270 kasus):** Modul mensyaratkan minimal 75% target kasus selesai pada Minggu 5 (minimal 203 dari 270 kasus). Skrip `00_README/repair_headers.py` memulihkan seluruh **270 / 270 berkas terkorupsi** (100%) dari `03_WORKING_COPY/L01..L32/` ke `04_TOOL_OUTPUT/repaired/L01..L32/` dengan hanya mengganti byte indeks `0..N-1` menggunakan header ground truth dari `01_SOURCE/`.
2. **Exact Byte-Identical Integrity:** Seluruh **270 / 270 berkas hasil repair** memiliki nilai SHA-256 yang identik 100% dengan berkas asli pada `02_GROUND_TRUTH/source_manifest.csv` (`exact_repair = 270/270`, `failed = 0`).
3. **Validasi Ulang Deteksi & Openability:** Pengujian ulang pasca-repair menggunakan CLI `file 5.45` dan `Pillow 12.2.0` menunjukkan pemulihan penuh dari `0 / 270` (sebelum repair) menjadi **270 / 270 (100%)** terdeteksi dan **270 / 270 (100%)** lolos `Image.open()`, `verify()`, dan `load()`.
4. **Ketertelusuran Data & CoC:** Seluruh raw results (`repair_hash_check.csv`, `file_after_repair.csv`, `pillow_after_repair.csv`, `master_results_m5.csv`), tabel gabungan before/after (`06_ANALYSIS/repair_results.csv`), log waktu (`*_time.txt`), log teknis (`week5_execution.log`), dan catatan kronologis `02_GROUND_TRUTH/chain_of_custody.csv` tersimpan lengkap.

---

## 2. Progres Target Minggu 5

| Format Citra | Total Kasus | Target Minimum Modul (>=75%) | Realisasi Minggu 5 | Exact Repair (`SHA-256 Match`) | Status |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **JPEG** | 90 (15 x 6 level) | 68 | **90** | **90 / 90 (100%)** | Selesai |
| **PNG** | 90 (15 x 6 level) | 68 | **90** | **90 / 90 (100%)** | Selesai |
| **BMP** | 90 (15 x 6 level) | 68 | **90** | **90 / 90 (100%)** | Selesai |
| **TOTAL** | **270** | **203** | **270 (100%)** | **270 / 270 (100%)** | **PASS** |

*Catatan cakupan:* Target 270/270 kasus terpenuhi untuk pipeline `repair_headers.py`, `file 5.45`, `Pillow 12.2.0`, `fidentify 7.2`, dan `PhotoRec 7.2` (`photorec_win.exe` dieksekusi dengan elevasi Administrator pada 6 container `L01.dd..L32.dd`) untuk 1 run utama (`R1`). Replikasi 3x (`R1`, `R2`, `R3`) dijadwalkan pada **Minggu 6** sesuai jadwal 8 minggu pada modul.

---

## 3. Prosedur Transparent Header Repair (`00_README/repair_headers.py`)

1. Memverifikasi integritas seluruh 45 berkas baseline `01_SOURCE/` terhadap `02_GROUND_TRUTH/source_manifest.csv` sebelum dan sesudah proses repair.
2. Memverifikasi seluruh 270 berkas salinan kerja `03_WORKING_COPY/` terhadap `02_GROUND_TRUTH/corruption_manifest.csv`, termasuk memastikan hanya byte `0..N-1` yang berisi `0x00` dan byte mulai indeks `N` identik dengan `01_SOURCE/`.
3. Menulis berkas hasil perbaikan ke `04_TOOL_OUTPUT/repaired/L<level>/<filename>` dengan mengganti tepat `N` byte awal (`original_data[:N]`), tanpa memodifikasi `01_SOURCE/` maupun `03_WORKING_COPY/`.
4. Mencatat `runtime_sec` per berkas menggunakan `time.perf_counter()` serta menghasilkan `05_RAW_RESULTS/repair_hash_check.csv` dan `05_RAW_RESULTS/repair_time.txt`.

---

## 4. Hasil Validasi Sebelum vs Sesudah Repair (`00_README/validate_repair.py`)

### 4.1 Ringkasan Metrik Gabungan (`06_ANALYSIS/repair_results.csv`)

| Metrik Evaluasi | Sebelum Repair | Sesudah Repair | Keterangan |
|---|:---:|:---:|---|
| Deteksi `file` / `libmagic` benar | **0 / 270 (0,0%)** | **270 / 270 (100,0%)** | Pre: `file_detection.csv` & `file 5.45` (`0/270`); Post: `file 5.45` (`270/270`) |
| Deteksi `fidentify 7.2` (PhotoRec DB) | **0 / 270 (0,0%)** | **270 / 270 (100,0%)** | Pre: `0/270` (`unknown`); Post: `270/270` (`jpg`, `png`, `bmp`) |
| Carving `PhotoRec 7.2` (`photorec_win.exe`) | **0 / 270 carved (0,0%)** | - | `6 / 6` container `L01..L32.dd` selesai (`rc=0`), `0` file ter-carve (`896 sectors contain unknown data`) |
| Openable & verified (`Pillow 12.2.0`) | **0 / 270 (0,0%)** | **270 / 270 (100,0%)** | Pre: `UnidentifiedImageError`; Post: `open()`, `verify()`, `load()` sukses |
| `repair_attempted` | - | **270 / 270 (100,0%)** | 0 failed runs |
| `hash_after_repair_match` / `exact_repair` | - | **270 / 270 (100,0%)** | SHA-256 hasil repair identik 100% dengan `01_SOURCE/` |

### 4.2 Perbandingan per Format dan Level Korupsi (`L01` s.d. `L32`)

| Format | Level (`N` byte) | Kasus | `detected_before` (`file`) | `openable_before` (`Pillow`) | `detected_after` (`file 5.45`) | `openable_after` (`Pillow 12.2.0`) | `exact_repair` (`SHA-256`) |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| JPEG | L01 - L32 | 15 per level (90) | 0 / 15 | 0 / 15 | 15 / 15 | 15 / 15 | 15 / 15 |
| PNG | L01 - L32 | 15 per level (90) | 0 / 15 | 0 / 15 | 15 / 15 | 15 / 15 | 15 / 15 |
| BMP | L01 - L32 | 15 per level (90) | 0 / 15 | 0 / 15 | 15 / 15 | 15 / 15 | 15 / 15 |

### 4.3 Ringkasan Runtime per Tool (270 Berkas, `R1`)

| Tool & Versi | Total Waktu Skrip (`*_time.txt`) | Median per Berkas | Rentang (`min` - `max`) | Failed Runs |
|---|---:|---:|---:|:---:|
| `repair_headers.py 1.0` | `0,4011 s` | `0,000854 s` | `0,000639 s` - `0,045136 s` | `0` |
| `file 5.45` (pre-repair CLI) | `19,4753 s` | - | - | `0` |
| `file 5.45` (post-repair CLI) | `18,7628 s` | `0,066623 s` | `0,061897 s` - `0,083548 s` | `0` |
| `Pillow 12.2.0` (post-repair) | `0,1355 s` | `0,000301 s` | `0,000247 s` - `0,024870 s` | `0` |
| `fidentify 7.2` (pre-repair) | `8,72 s` | - | - | `0` |
| `fidentify 7.2` (post-repair) | `8,84 s` | `0,0310 s` | `0,0255 s` - `0,1051 s` | `0` |
| `PhotoRec 7.2` (`L01..L32.dd`, elevated) | `12,5060 s` | `2,0789 s` | `2,0617 s` - `2,1282 s` | `0` (`0` file ter-carve) |

*Catatan teknis:* `file 5.45` dijalankan sebagai proses CLI eksternal per berkas (`--mime-type` + deskripsi), sehingga latensi per berkas lebih tinggi (`~66,6 ms`) dibanding library in-process Python (`Pillow` `~0,30 ms`).

---

## 5. Observasi Awal RQ3 & Issue Log

### 5.1 Jawaban Awal RQ3
Ketika byte header ground truth dari sumber asli tersedia dan kerusakan hanya berupa *zero-overwrite* pada `1..32` byte awal (offset `0`), prosedur *transparent header repair* memulihkan **100% deteksi signature (`270/270`)**, **100% openability (`270/270`)**, dan **100% exact byte-identical integrity (`270/270`)**. Keberhasilan ini bergantung pada ketersediaan `N` byte header asli yang tersimpan pada `02_GROUND_TRUTH/corruption_manifest.csv` dan `01_SOURCE/`.

### 5.2 Issue Log Minggu 5 (Sesuai Tabel Modul Bagian 7)

| ID Issue | Deskripsi Kendala / Temuan | Dampak | Mitigasi / Status |
|---|---|---|---|
| **ISS-M5-01** | Modul `python-magic` tidak terpasang di runtime Python `3.13.0` (`ModuleNotFoundError: No module named 'magic'`). | `detect_file_magic.py` dan `validate_sources.py` tidak dapat berjalan langsung di Python `3.13.0`. | Menggunakan CLI resmi `file.exe` (`file 5.45`) pada `validate_repair.py` dan menjalankan ulang scan pra-repair (`file_before_repair_cli.txt`) serta pasca-repair (`file_after_repair.txt`) secara konsisten. |
| **ISS-M5-02** | `file 5.45` melaporkan BMP hasil repair sebagai `image/bmp`, sedangkan `python-magic` pada environment Minggu 4 mengharapkan `image/x-ms-bmp` atau `image/bmp`. | Perlu aturan pencocokan MIME yang menerima kedua representasi resmi BMP. | `EXPECTED_MIMES["BMP"]` menerima `{"image/bmp", "image/x-ms-bmp"}`; seluruh 90 BMP pasca-repair terdeteksi valid sebagai `image/bmp`. |
| **ISS-M5-03** | Eksekusi awal `photorec_win.exe 7.2` dari sesi non-admin diblokir Windows UAC (`[WinError 740]`). Setelah dijalankan ulang oleh operator dengan elevasi Administrator (`6/6` container `rc=0`), PhotoRec mengembalikan `0` file ter-carve di `L01..L32.dd` (`896 sectors contain unknown data`). | Percobaan awal gagal (`6/6` failed run tercatat di log/CoC); run elevasi membuktikan signature carver juga gagal total saat magic bytes awal rusak. | Run gagal awal tetap dipertahankan pada `week5_execution.log` dan CoC; log asli `05_RAW_RESULTS/photorec.log`, `photorec_failed_runs.csv` (`6/6 SUCCESS, recovered=0`), dan `master_results_m5.csv` (`detected=0, fn=1` untuk 270 baris PhotoRec) tersimpan. Catatan teknis: selain header korup, separator `4096` byte dari Modul §4.1 membuat berkas ke-2..45 tidak rata sektor `512` byte, namun berkas ke-1 (`BMP_01.bmp` di offset `0`) juga gagal terdeteksi. |
| **ISS-M5-04** | Replikasi independen 3x (`R1`, `R2`, `R3`) belum dilakukan pada Minggu 5. | Metrik `reproducibility_rate` antar-run belum dihitung. | Dijadwalkan pada Minggu 6 sesuai jadwal 8 minggu modul. |

---

## 6. Daftar Artefak Output Minggu 5

- **Skrip Reproducible:** `00_README/repair_headers.py`, `00_README/validate_repair.py`, `00_README/build_level_containers.py`, `00_README/run_photorec_and_fidentify.py`
- **Repaired Working Files (270 berkas) & Container `.dd` (6 berkas):** `04_TOOL_OUTPUT/repaired/L01..L32/`, `04_TOOL_OUTPUT/containers/L01.dd..L32.dd`
- **Raw Results & Timing Logs:**
  - `05_RAW_RESULTS/repair_hash_check.csv` & `05_RAW_RESULTS/repair_time.txt`
  - `05_RAW_RESULTS/file_before_repair_cli.txt` & `05_RAW_RESULTS/file_before_repair_cli_time.txt`
  - `05_RAW_RESULTS/file_after_repair.txt`, `05_RAW_RESULTS/file_after_repair.csv`, `05_RAW_RESULTS/file_after_repair_time.txt`
  - `05_RAW_RESULTS/pillow_after_repair.csv` & `05_RAW_RESULTS/pillow_after_repair_time.txt`
  - `05_RAW_RESULTS/container_sha256.txt` & `05_RAW_RESULTS/container_build_time.txt`
  - `05_RAW_RESULTS/photorec.log`, `05_RAW_RESULTS/photorec_execution.log`, `05_RAW_RESULTS/photorec_failed_runs.csv`, `05_RAW_RESULTS/photorec_time.txt`, `04_TOOL_OUTPUT/photorec_out/L01.1..L32.1/report.xml`
  - `05_RAW_RESULTS/fidentify.log`, `05_RAW_RESULTS/fidentify_before_repair.txt`, `05_RAW_RESULTS/fidentify_before_repair.csv`, `05_RAW_RESULTS/fidentify_before_repair_time.txt`
  - `05_RAW_RESULTS/fidentify_after_repair.txt`, `05_RAW_RESULTS/fidentify_after_repair.csv`, `05_RAW_RESULTS/fidentify_after_repair_time.txt`
  - `05_RAW_RESULTS/master_results_m5.csv` (1.350 baris skema kanonik Modul §6.G + §8.1: `repair_headers.py`, `file 5.45`, `Pillow 12.2.0`, `fidentify 7.2`, dan failed runs `PhotoRec 7.2`)
  - `05_RAW_RESULTS/week5_execution.log`
- **Before/After Analysis CSV:** `06_ANALYSIS/repair_results.csv` (270 baris)
- **Visual Decode Verification:** `07_SCREENSHOTS/repaired_render_verification.png` (perbandingan render piksel Pillow `01_SOURCE` vs `04_TOOL_OUTPUT/repaired`)
- **Chain of Custody:** `02_GROUND_TRUTH/chain_of_custody.csv`

---

## 7. Protokol Integritas & Log Chain of Custody (CoC)

Seluruh kegiatan Minggu 5—termasuk verifikasi integritas pra-repair (`45/45` baseline *read-only* dan `270/270` korup), eksekusi `repair_headers.py`, validasi pasca-repair (`file 5.45`, `Pillow 12.2.0`, `fidentify 7.2`), pembuatan kontainer `.dd`, percobaan awal `PhotoRec 7.2` yang diblokir UAC (`[WinError 740]`), hingga eksekusi ulang dengan elevasi Administrator—dicatat secara *append-only* pada `02_GROUND_TRUTH/chain_of_custody.csv` lengkap dengan *hash* SHA-256 setiap berkas keluaran. Berkas asli pada `01_SOURCE/` diverifikasi tetap *unaltered*.
