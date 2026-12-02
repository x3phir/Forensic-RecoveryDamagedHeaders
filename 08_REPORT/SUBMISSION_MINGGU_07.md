# LAPORAN SUBMISSION MINGGU 7
## Sub-Riset: DF07 — Deteksi dan Recovery File dengan Damaged Header
**Mata Kuliah:** Riset Forensik Digital (2026/2027)  
**Kelompok:** Kelompok 7 (Harri Supriadi, Mohammad Mudrik Mujayyin, Nadhif Arva Anargya)  
**Fokus Minggu 7:** Analisis Statistik Lengkap (*Threshold*, Metrik Klasifikasi, *Paired Comparison*, Statistik *Runtime*) dan Pembuatan 4 Visualisasi Utama (`06_ANALYSIS/`)

---

### DAFTAR ISI DOKUMEN
1. **Ringkasan Eksekutif Minggu 7**
2. **Analisis Ambang Batas Kegagalan (`week7_thresholds_summary.csv` — RQ1)**
3. **Metrik Klasifikasi, Pemulihan, & *Paired Comparison* (RQ2 & RQ3)**
4. **Statistik Reproduksibilitas & Distribusi *Runtime* (`week7_runtime_statistics.csv`)**
5. **Ringkasan 4 Visualisasi Utama (`06_ANALYSIS/figures/`)**
6. **Daftar Artefak Output Minggu 7**
7. **Protokol Integritas & Log Chain of Custody (CoC)**

---

## 1. Ringkasan Eksekutif Minggu 7

Pada tahapan Minggu ke-7, Kelompok 7 mengeksekusi analisis statistik penuh dan menghasilkan 4 visualisasi berbasis data terukur dari `05_RAW_RESULTS/master_results.csv` (`4.050` baris) dan `05_RAW_RESULTS/week6/photorec_repaired_check.csv`:
1. **Penetapan Ambang Batas Kegagalan (RQ1):** Seluruh kombinasi format (JPEG, PNG, BMP) dan perangkat (`file 5.45`, `fidentify 7.2`, `PhotoRec 7.2`, `Pillow 12.2.0`) memiliki ***First-Failure Threshold* = `L01` (1 byte)** dan ***Majority-Failure Threshold* = `L01` (1 byte)** dengan tingkat kegagalan 100% (`15/15` per level).
2. **Perbandingan Berpasangan & Efektivitas Repair (RQ2 & RQ3):** *Paired agreement* antar-perangkat mencapai **100% (`270/270`, 0 *disagreement*)** baik pra-repair (`0/270` lolos) maupun pasca-repair (`270/270` lolos untuk `file 5.45`, `fidentify 7.2`, `Pillow 12.2.0`, dan *exact SHA-256 match*). Validasi silang `PhotoRec 7.2` pada 6 kontainer hasil repair meng-carve `BMP_01.bmp` pada offset 0 (`6/6` kontainer; `6/270 = 2,2%`) karena berkas ke-2..45 tidak sejajar batas sektor 512 byte.
3. **4 Visualisasi Reproducible (300 DPI):** Seluruh 4 tabel CSV analisis dan 4 grafik (`fig1`–`fig4`) dibangkitkan secara deterministik oleh `00_README/generate_week7_analysis.py`.

---

## 2. Analisis Ambang Batas Kegagalan (`week7_thresholds_summary.csv` — RQ1)

| Format | Perangkat Uji | First-Failure Threshold | Majority-Failure Threshold | L01 | L02 | L04 | L08 | L16 | L32 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **JPEG** | `file 5.45`, `fidentify 7.2`, `PhotoRec 7.2`, `Pillow 12.2.0` | **L01** | **L01** | 15/15 (100%) | 15/15 (100%) | 15/15 (100%) | 15/15 (100%) | 15/15 (100%) | 15/15 (100%) |
| **PNG** | `file 5.45`, `fidentify 7.2`, `PhotoRec 7.2`, `Pillow 12.2.0` | **L01** | **L01** | 15/15 (100%) | 15/15 (100%) | 15/15 (100%) | 15/15 (100%) | 15/15 (100%) | 15/15 (100%) |
| **BMP** | `file 5.45`, `fidentify 7.2`, `PhotoRec 7.2`, `Pillow 12.2.0` | **L01** | **L01** | 15/15 (100%) | 15/15 (100%) | 15/15 (100%) | 15/15 (100%) | 15/15 (100%) | 15/15 (100%) |

---

## 3. Metrik Klasifikasi, Pemulihan, & *Paired Comparison* (RQ2 & RQ3)

### 3.1 Metrik Klasifikasi & Pemulihan (`week7_classification_recovery_metrics.csv`)

| Tahap | Perangkat / Metrik | Total Kasus | TP | FP | TN | FN | Precision | Recall | F1-score |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Before Repair | `file 5.45` | 270 | 0 | 0 | 0 | 270 | 0,000 | 0,000 | 0,000 |
| Before Repair | `fidentify 7.2` | 270 | 0 | 0 | 0 | 270 | 0,000 | 0,000 | 0,000 |
| Before Repair | `PhotoRec 7.2` | 270 | 0 | 0 | 0 | 270 | 0,000 | 0,000 | 0,000 |
| Before Repair | `Pillow 12.2.0` | 270 | 0 | 0 | 0 | 270 | 0,000 | 0,000 | 0,000 |
| After Repair | `file 5.45` | 270 | 270 | 0 | 0 | 0 | 1,000 | 1,000 | 1,000 |
| After Repair | `fidentify 7.2` | 270 | 270 | 0 | 0 | 0 | 1,000 | 1,000 | 1,000 |
| After Repair | `Pillow 12.2.0` | 270 | 270 | 0 | 0 | 0 | 1,000 | 1,000 | 1,000 |
| After Repair | *Exact SHA-256 Match* | 270 | 270 | 0 | 0 | 0 | 1,000 | 1,000 | 1,000 |

### 3.2 *Paired Comparison* (`week7_paired_comparison.csv`)

| Pasangan Perangkat | Total Kasus | Keduanya Sukses | Keduanya Gagal | Disagreement | Agreement Rate |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `file` vs. `fidentify` (Before) | 270 | 0 | 270 | 0 | **1,000 (100%)** |
| `file` vs. `PhotoRec` (Before) | 270 | 0 | 270 | 0 | **1,000 (100%)** |
| Signature (`file`) vs. Parser (`Pillow`) (Before) | 270 | 0 | 270 | 0 | **1,000 (100%)** |
| `file` vs. `Pillow` (After Repair) | 270 | 270 | 0 | 0 | **1,000 (100%)** |

---

## 4. Statistik Reproduksibilitas & Distribusi *Runtime* (`week7_runtime_statistics.csv`)

| Perangkat & Versi | Kasus / Rep | Total Baris (`R1–R3`) | Identik | Reproducibility | Median (ms) | IQR (ms) | Rentang Min–Maks (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Pillow 12.2.0` | 270 | 810 | 270/270 | **1,000** | 0,584 | 0,120 | 0,449 – 126,009 |
| `repair_headers.py 1.0` | 270 | 810 | 270/270 | **1,000** | 0,755 | 0,233 | 0,593 – 33,758 |
| `fidentify 7.2` | 270 | 810 | 270/270 | **1,000** | 60,796 | 8,300 | 50,280 – 119,754 |
| `file 5.45` | 270 | 810 | 270/270 | **1,000** | 68,968 | 8,180 | 61,515 – 164,247 |
| `PhotoRec 7.2 (photorec_win.exe)` | 270 | 810 | 270/270 | **1,000** | 2.070,274 | 11,778 | 2.057,474 – 2.085,524 |

---

## 5. Ringkasan 4 Visualisasi Utama (`06_ANALYSIS/figures/`)

1. **Gambar 1 (`fig1_rq1_failure_threshold_curve.png`):** Kurva ambang kegagalan deteksi dan *openability* dari kondisi bersih (`0 B`) hingga `L32` (`32 B`), menunjukkan penurunan 100% serentak pada `L01` (1 byte) untuk JPEG, PNG, dan BMP.
2. **Gambar 2 (`fig2_rq2_rq3_before_vs_after_repair.png`):** Perbandingan performa antar-tool sebelum vs. sesudah *header repair* (`file`, `fidentify`, `Pillow`, dan *Exact SHA-256* meningkat dari 0% ke 100%; `PhotoRec` validasi silang kontainer mencapai `6/270 = 2,2%` / 6 dari 6 kontainer pada offset 0 karena faktor *512-byte sector alignment*).
3. **Gambar 3 (`fig3_runtime_efficiency_per_tool.png`):** Perbandingan median, IQR, dan rentang min–maks *runtime* (skala logaritmik) pada 810 eksekusi per perangkat (`R1`–`R3`).
4. **Gambar 4 (`fig4_error_analysis_matrix.png`):** Matriks *error analysis* 3 format $\times$ 6 level korupsi sebelum repair (`0/15` di seluruh 18 sel) vs. sesudah repair (`15/15` pulih dan cocok SHA-256 di seluruh 18 sel).

---

## 6. Daftar Artefak Output Minggu 7

- **Skrip Regenerasi Analisis & Grafik:** `00_README/generate_week7_analysis.py`
- **Final Analysis CSVs (`06_ANALYSIS/`):**
  - `week7_thresholds_summary.csv`
  - `week7_classification_recovery_metrics.csv`
  - `week7_paired_comparison.csv`
  - `week7_runtime_statistics.csv`
- **4 Visualisasi 300 DPI (`06_ANALYSIS/figures/`):**
  - `fig1_rq1_failure_threshold_curve.png`
  - `fig2_rq2_rq3_before_vs_after_repair.png`
  - `fig3_runtime_efficiency_per_tool.png`
  - `fig4_error_analysis_matrix.png`

---

## 7. Protokol Integritas & Log Chain of Custody (CoC)

Seluruh angka pada tabel dan grafik Minggu 7 diturunkan langsung secara terprogram dari `05_RAW_RESULTS/master_results.csv` (SHA-256 `50ee306456d9d7ba`) dan `05_RAW_RESULTS/week6/photorec_repaired_check.csv` tanpa pengubahan manual. Koreksi audit terhadap Gambar 2 (batang PhotoRec CV) dan penataan legenda Gambar 2 & Gambar 3 telah dicatat pada `02_GROUND_TRUTH/chain_of_custody.csv` (`W7-W8-AUDIT`).
