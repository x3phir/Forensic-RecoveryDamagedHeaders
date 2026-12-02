# LAPORAN SUBMISSION MINGGU 6
## Sub-Riset: DF07 - Deteksi dan Recovery File dengan Damaged Header
**Mata Kuliah:** Riset Forensik Digital (2026/2027)  
**Kelompok:** Kelompok 7 (Harri Supriadi, Mohammad Mudrik Mujayyin, Nadhif Arva Anargya)  
**Fokus Minggu 6:** Replikasi 3x (`R1`, `R2`, `R3`), Cross-Tool Validation (`file 5.45`, `fidentify 7.2`, `PhotoRec 7.2`, `Pillow 12.2.0`), dan Finalisasi Dataset (`master_results.csv`)

---

### DAFTAR ISI DOKUMEN
1. **Ringkasan Eksekutif Minggu 6**
2. **Hasil Replikasi 3x (`R1`, `R2`, `R3`) & Statistik Runtime**
3. **Cross-Tool Comparison & Temuan Alignment Container `.dd`**
4. **Artefak Final Minggu 6**
5. **Protokol Integritas & Log Chain of Custody (CoC)**

---

## 1. Ringkasan Eksekutif Minggu 6

Pada Minggu ke-6, Kelompok 7 menyelesaikan seluruh rangkaian **replikasi 3 kali (`R1`, `R2`, `R3`)**, **validasi silang antar-tool (*cross-tool comparison*)**, dan **finalisasi dataset eksperimen**:
1. **Replikasi 3x Penuh (4.050 Baris Data):** Seluruh 270 kasus (`45` source x `6` level) dijalankan ulang secara independen sebanyak 3 kali (`R1`, `R2`, `R3`) untuk lima komponen (`repair_headers.py 1.0`, `file 5.45`, `Pillow 12.2.0`, `fidentify 7.2`, dan `PhotoRec 7.2`), menghasilkan **`05_RAW_RESULTS/master_results.csv`** dengan **4.050 baris** dan **4.050 `case_id` unik** sesuai skema kanonik 25 kolom (Modul §6.G + §8.1).
2. **Reproducibility 100%:** Kelima tool mencatat **`reproducibility_rate = 1,0000` (`270/270` identik pada `R1`, `R2`, `R3`)** dengan catatan runtime per replikasi (median dan IQR) tersimpan di `06_ANALYSIS/replication_summary.csv`.
3. **Cross-Tool & Carving Cross-Validation:** `file 5.45`, `fidentify 7.2`, `PhotoRec 7.2`, dan `Pillow 12.2.0` mencapai **100% kesepakatan (`270/270`)** sebelum repair (`0/270` lolos) dan **100% kesepakatan (`270/270`)** sesudah repair (`file`, `fidentify`, `Pillow` `270/270` lolos). Cross-validation `PhotoRec 7.2` pada container `.dd` hasil repair (`04_TOOL_OUTPUT/containers_repaired/L01..L32_repaired.dd`) berhasil meng-carve `BMP_01.bmp` pada offset `0` (`6/6` container, `12.342` byte, **100% SHA-256 cocok dengan `01_SOURCE/BMP_01.bmp`**), membuktikan bahwa kegagalan carving sebelum repair disebabkan oleh rusaknya magic bytes awal.
4. **Hardening Reproducibility Skrip Baseline:** Bug non-determinisme `hash()` pada `00_README/generate_sources.py` diperbaiki dengan `hashlib.sha256` + guard anti-overwrite, dan `00_README/validate_sources.py` dilengkapi fallback CLI `file` serta terverifikasi lulus `EXIT 0` (`45/45`).

---

## 2. Hasil Replikasi 3x (`R1`, `R2`, `R3`) & Statistik Runtime

Ringkasan dari `06_ANALYSIS/replication_summary.csv` (`270` kasus per replikasi x `3` replikasi = `810` baris per tool):

| Tool & Versi | Kasus / Run | Replikasi | Identik (`R1=R2=R3`) | `reproducibility_rate` | Median Runtime | IQR Runtime | Rentang (`min` - `max`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `repair_headers.py 1.0` | 270 | 3 | 270 | **1,0000** | `0,000755 s` | `0,000233 s` | `0,000593` - `0,033758 s` |
| `Pillow 12.2.0` | 270 | 3 | 270 | **1,0000** | `0,000584 s` | `0,000122 s` | `0,000449` - `0,126009 s` |
| `fidentify 7.2` | 270 | 3 | 270 | **1,0000** | `0,060796 s` | `0,008317 s` | `0,050280` - `0,119754 s` |
| `file 5.45` | 270 | 3 | 270 | **1,0000** | `0,068969 s` | `0,008207 s` | `0,061515` - `0,164247 s` |
| `PhotoRec 7.2 (photorec_win.exe)` | 270 | 3 | 270 | **1,0000** | `2,070274 s` | `0,011778 s` | `2,057474` - `2,085524 s` |

Total waktu eksekusi per run replikasi (`05_RAW_RESULTS/week6/*_time.txt`):
- **Repair:** `R1 = 0,3627 s`, `R2 = 0,2803 s`, `R3 = 0,3843 s` (`270/270` exact SHA-256 match di semua run).
- **`file 5.45` (pre + post per item):** `R1 = 19,60 s`, `R2 = 19,16 s`, `R3 = 18,88 s` (`0 -> 270/270` di semua run).
- **`Pillow 12.2.0` (pre + post per item):** `R1 = 0,2900 s`, `R2 = 0,1652 s`, `R3 = 0,1618 s` (`0 -> 270/270` di semua run).
- **`fidentify 7.2` (pre + post per item):** `R1 = 16,57 s`, `R2 = 16,76 s`, `R3 = 16,01 s` (`0 -> 270/270` di semua run).
- **`PhotoRec 7.2` (`18/18` container runs `L01..L32.dd` across `R1-R3`):** seluruh `18/18` sukses keluar `rc=0`, hasil carved `0` berkas pada seluruh level.

---

## 3. Cross-Tool Comparison & Temuan Alignment Container `.dd`

Berdasarkan `06_ANALYSIS/cross_tool_comparison.csv` dan `05_RAW_RESULTS/week6/photorec_repaired_check.csv`:
- **Paired Comparison Sebelum Repair (`270` kasus):** `file 5.45`, `fidentify 7.2`, `PhotoRec 7.2`, dan `Pillow 12.2.0` sepakat **270 / 270 (100%)** bahwa berkas terkorupsi `L01..L32` gagal dideteksi dan gagal dibuka (`before_all_agree = 270/270`).
- **Paired Comparison Sesudah Repair (`270` kasus):** `file 5.45`, `fidentify 7.2`, dan `Pillow 12.2.0` sepakat **270 / 270 (100%)** bahwa berkas hasil repair terdeteksi benar dan dapat dibuka (`after_all_agree = 270/270`).
- **Cross-Validation Carving `PhotoRec 7.2` pada Container Hasil Repair (`L01_repaired.dd..L32_repaired.dd`):**
  - Pada 6 container hasil repair, `PhotoRec 7.2` berhasil mengekstrak `1` file per container (`f0000000.bmp`, `12.342` byte, `6/6` openable oleh Pillow, dan **6/6 SHA-256 identik dengan `01_SOURCE/BMP_01.bmp`**).
  - Sebaliknya, pada container terkorupsi `L01.dd..L32.dd`, `BMP_01.bmp` yang juga berada tepat di offset `0` gagal ter-carve (`0/18` run).
  - **Temuan metodologis penting:** berkas ke-2 s.d. ke-45 dalam container `.dd` tidak ter-carve oleh PhotoRec pada container hasil repair karena skrip modul Langkah 4.1 (`sep = b'\x00' * 4096`) menggabungkan file berukuran non-kelipatan `512` byte (`12.342 + 4.096 = 16.438` byte, `16438 % 512 = 54`), sehingga header berkas ke-2 dan seterusnya tidak jatuh pada batas sektor `512` byte yang dipindai PhotoRec. Temuan ini didokumentasikan eksplisit sebagai batasan konstruksi container di luar kerusakan header.

---

## 4. Artefak Final Minggu 6

- **Dataset Final Gabungan:** `05_RAW_RESULTS/master_results.csv` (`4.050` baris, `25` kolom kanonik Modul §6.G + §8.1)
- **Skrip Minggu 6 & Hardening:**
  - `00_README/run_week6_replication.py`
  - `00_README/run_week6_photorec_rep.py`
  - `00_README/finalize_week6_data.py`
  - `00_README/generate_sources.py` (seed deterministik SHA-256 + overwrite guard) & `00_README/validate_sources.py` (fallback CLI `file`)
- **Output Replikasi & Container Repaired:**
  - `04_TOOL_OUTPUT/replicated/R1..R3/` (`3 x 270 = 810` berkas repaired terverifikasi)
  - `04_TOOL_OUTPUT/containers_repaired/L01..L32_repaired.dd` & `05_RAW_RESULTS/week6/container_repaired_sha256.txt`
  - `04_TOOL_OUTPUT/photorec_rep/R1..R3/` & `04_TOOL_OUTPUT/photorec_rep/cross_val_repaired/`
  - `05_RAW_RESULTS/week6/` (`R{1,2,3}_{repair,file,pillow,fidentify}.csv`, `*_time.txt`, `photorec_rep_runs.csv`, `photorec_repaired_check.csv`, `photorec_logs/`)
  - `05_RAW_RESULTS/week6_execution.log`
- **Tabel Ringkasan Minggu 6:** `06_ANALYSIS/replication_summary.csv`, `06_ANALYSIS/cross_tool_comparison.csv`
- **Bukti Visual Eksekusi Elevated:** `07_SCREENSHOTS/run_week6_photorec_rep.png` (tangkapan layar terminal PowerShell Administrator `run_week6_photorec_rep.py`)
- **Chain of Custody:** `02_GROUND_TRUTH/chain_of_custody.csv`

---

## 5. Protokol Integritas & Log Chain of Custody (CoC)

Seluruh eksekusi replikasi `R1`, `R2`, dan `R3`, pembangunan kontainer hasil perbaikan (`L01_repaired.dd`–`L32_repaired.dd`), validasi silang `PhotoRec 7.2`, serta finalisasi `05_RAW_RESULTS/master_results.csv` (`4.050` baris, SHA-256 `50ee306456d9d7ba`) telah dicatat secara kronologis pada `02_GROUND_TRUTH/chain_of_custody.csv`. Integritas 45 berkas sumber di `01_SOURCE/` diverifikasi ulang oleh `validate_sources.py` (`EXIT 0`, `45/45` cocok) tanpa modifikasi satu byte pun.
