# AUDIT REPRODUKSIBILITAS & KONSISTENSI FINAL — MINGGU 8 (DF07)

**Proyek:** DF07 — Deteksi dan Recovery File dengan Damaged Header  
**Kelompok:** Kelompok 7 (Harri Supriadi, Mohammad Mudrik Mujayyin, Nadhif Arva Anargya)  
**Tanggal Audit:** 2026-12-02  
**Commit Baseline Sebelum Audit:** `c1921a6` (`DF07_Kelompok07_Minggu03`)

---

## 1. Checklist Final Sebelum Submit (Modul §12 & AGENTS.md §22)

| No | Item Audit | Status | Bukti Terverifikasi |
| :---: | :--- | :---: | :--- |
| 1 | 45 source images (`01_SOURCE/`) utuh & *read-only* | **PASS** | `validate_sources.py` → `EXIT 0` (15 JPEG, 15 PNG, 15 BMP; 45/45 SHA-256 cocok `source_manifest.csv`) |
| 2 | 6 corruption levels (`L01`–`L32`) | **PASS** | `L01` (1B), `L02` (2B), `L04` (4B), `L08` (8B), `L16` (16B), `L32` (32B) |
| 3 | 270 corrupted files (`03_WORKING_COPY/`) | **PASS** | `validate_corruption.py` → `EXIT 0` (270/270 tepat `0x00` di `0..N-1`, identik di `N..EOF`, baseline utuh) |
| 4 | Source manifest & Corruption manifest | **PASS** | `02_GROUND_TRUTH/source_manifest.csv` (45 baris), `corruption_manifest.csv` (270 baris) |
| 5 | Chain of Custody append-only | **PASS** | `02_GROUND_TRUTH/chain_of_custody.csv` (mencatat seluruh tahap M3–M8 termasuk failed runs) |
| 6 | Raw tool outputs & failed runs preserved | **PASS** | `05_RAW_RESULTS/` (`file_*`, `fidentify_*`, `pillow_*`, `photorec.log`, `photorec_failed_runs.csv`, `week5_execution.log`, `week6/`) |
| 7 | Repair outputs & hash validation | **PASS** | `04_TOOL_OUTPUT/repaired/` (270 berkas), `repair_hash_check.csv` (270/270 exact SHA-256) |
| 8 | Repeated runs (`R1`, `R2`, `R3`) | **PASS** | `04_TOOL_OUTPUT/replicated/R1..R3/` (810 berkas) + `05_RAW_RESULTS/week6/` (100% reproducible) |
| 9 | Master CSV kanonik (25 kolom) | **PASS** | `05_RAW_RESULTS/master_results.csv` (`4.050` baris, `4.050` unique `case_id`, SHA-256 `50ee306456d9d7ba`) |
| 10 | Threshold & Statistical Analysis CSV | **PASS** | `06_ANALYSIS/week7_{thresholds_summary,classification_recovery_metrics,paired_comparison,runtime_statistics}.csv` |
| 11 | Minimal 4 meaningful figures regenerable via script | **PASS** | `00_README/generate_week7_analysis.py` → 4 PNG 300 DPI di `06_ANALYSIS/figures/` |
| 12 | README dengan perintah replikasi ringkas | **PASS** | `README.md` (Root) memuat urutan perintah validasi, repair, dan regenerasi analisis/PDF |
| 13 | Mini-Paper Ilmiah Final (MD + PDF) | **PASS** | `08_REPORT/MINI_PAPER_DF07_KELOMPOK07.md` & `MINI_PAPER_DF07_KELOMPOK07.pdf` (19 halaman, Times New Roman, 4 gambar, 10 tabel, 13 referensi) |
| 14 | Pemisahan Results vs Discussion & Limitations jujur | **PASS** | Bagian 4 (Results murni) dipisah dari Bagian 5 (Discussion), Bagian 6 (Threats to Validity), dan Bagian 7 (Limitations) |
| 15 | Tidak ada data pribadi, credential, atau malware | **PASS** | Seluruh berkas uji adalah citra sintetik $64 \times 64$ px buatan skrip lokal |
| 16 | Konsistensi angka lintas artefak | **PASS** | Seluruh angka pada `README`, `manifests`, `raw results`, `master_results.csv`, `figures`, dan `MINI_PAPER` terverifikasi seragam |

---

## 2. Temuan Audit Minggu 8 & Perbaikan yang Diterapkan

Selama audit silang antara `master_results.csv`, `photorec_repaired_check.csv`, dan artefak Minggu 7 (`c1921a6`), ditemukan tiga celah reproduksibilitas/akurasi yang langsung diperbaiki:

1. **Koreksi Akurasi Data pada Gambar 2 (`fig2_rq2_rq3_before_vs_after_repair.png`):**
   - *Temuan:* Draf Gambar 2 sebelumnya menampilkan batang pasca-repair `PhotoRec 7.2 (Carving)` sebesar `100% (270/270)`, padahal data terukur pada `05_RAW_RESULTS/week6/photorec_repaired_check.csv` adalah `6/6` kontainer berhasil meng-carve `BMP_01.bmp` pada offset 0 (`6/270 = 2,2%`) karena berkas ke-2..45 tidak sejajar batas sektor 512 byte.
   - *Perbaikan:* Gambar 2 diregenerasi agar menampilkan `2.2% (6/270)*` dengan catatan kaki eksplisit mengenai fenomena *512-byte sector alignment*, selaras dengan Bagian 4.5 dan `SUBMISSION_MINGGU_06.md`.
2. **Perbaikan Tumpang-Tindih Legenda pada Gambar 2 dan Gambar 3:**
   - *Temuan:* Kotak legenda pada draf awal menutupi teks anotasi `100% (270/270)` (Gambar 2) dan `Median: 0.584 ms` (Gambar 3).
   - *Perbaikan:* Legenda dipindahkan ke atas sumbu grafik (`bbox_to_anchor`) dan seluruh 4 gambar diverifikasi secara visual tanpa tumpang-tindih.
3. **Penambahan Skrip Reproducible Minggu 7 & Builder PDF Minggu 8:**
   - *Temuan:* Repositori sebelumnya menyimpan 4 CSV dan 4 gambar Minggu 7 tanpa skrip pembangkitnya di `00_README/`.
   - *Perbaikan:* Ditambahkan `00_README/generate_week7_analysis.py` (SHA-256 `df43634e5ab874ae`) dan `00_README/build_mini_paper_pdf.py` (SHA-256 `f7026514f5a5e52a`) sehingga seluruh tabel, grafik, dan PDF mini-paper dapat diregenerasi secara deterministik.

---

## 3. Catatan Hash Artefak Final Minggu 8

| Artefak | Ukuran (Byte) | SHA-256 (16 Karakter Awal) |
| :--- | :---: | :---: |
| `05_RAW_RESULTS/master_results.csv` | 1.261.180 | `50ee306456d9d7ba` |
| `00_README/generate_week7_analysis.py` | 16.410 | `df43634e5ab874ae` |
| `00_README/build_mini_paper_pdf.py` | 13.584 | `f7026514f5a5e52a` |
| `06_ANALYSIS/figures/fig1_rq1_failure_threshold_curve.png` | 226.226 | `dfc26d51b84016c6` |
| `06_ANALYSIS/figures/fig2_rq2_rq3_before_vs_after_repair.png` | 231.112 | `bb0735fa9129d941` |
| `06_ANALYSIS/figures/fig3_runtime_efficiency_per_tool.png` | 169.022 | `39951ef7d8fdadaf` |
| `06_ANALYSIS/figures/fig4_error_analysis_matrix.png` | 273.482 | `430d88912a38e740` |
| `08_REPORT/MINI_PAPER_DF07_KELOMPOK07.md` | 45.687 | `e82250dba51084fd` |
| `08_REPORT/MINI_PAPER_DF07_KELOMPOK07.pdf` | 1.591.864 | `db7a7163bfb8f40c` |
