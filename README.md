# DF07: Deteksi dan Recovery File dengan Damaged Header
**Sub-Riset Forensik Digital (2026/2027) — Kelompok 7**

Repositori ini memuat implementasi eksperimen digital forensik terkontrol untuk menguji ketahanan alat deteksi signature dan image parser terhadap kerusakan header pada format JPEG, PNG, dan BMP, serta efektivitas transparent header repair berbasis ground truth.

---

## Status Progres Proyek: Minggu 6 (Sesuai Timeline)

Tahapan yang telah diselesaikan hingga **Minggu 6**:
- [x] **Minggu 1:** Mini proposal, identifikasi Research Questions (RQ1–RQ3), dan tinjauan literatur 10–15 referensi (`08_REPORT/mini_proposal.md`, `literature_matrix.md`).
- [x] **Minggu 2:** Experimental design matrix, data dictionary, dan pre-registration (`08_REPORT/SUBMISSION_MINGGU_02.md`, `08_REPORT/pre_registration.md`).
- [x] **Minggu 3:** Pembuatan dataset baseline 45 citra sintetis (`01_SOURCE/`), pencatatan ground-truth hash SHA-256 (`02_GROUND_TRUTH/source_manifest.csv`), dan pelaksanaan **Pilot Study (5 kasus sampel)** (`08_REPORT/SUBMISSION_MINGGU_03.md`, `05_RAW_RESULTS/pilot_study_results.csv`).
- [x] **Minggu 4:** Eksperimen utama tahap 1 (Injeksi korupsi 270 berkas di `03_WORKING_COPY/`, validasi biner zero-overwrite, uji deteksi pra-repair libmagic & Pillow, serta raw result CSV) (`08_REPORT/SUBMISSION_MINGGU_04.md`).
- [x] **Minggu 5:** Eksperimen utama tahap 2 (Transparent header repair 270 berkas ke `04_TOOL_OUTPUT/repaired/`, validasi ulang `file 5.45`, `Pillow 12.2.0`, `fidentify 7.2`, `PhotoRec 7.2`, `06_ANALYSIS/repair_results.csv`, dan `08_REPORT/SUBMISSION_MINGGU_05.md`).
- [x] **Minggu 6:** Replikasi 3x (`R1`, `R2`, `R3`) pada 5 tool (`4.050` baris `05_RAW_RESULTS/master_results.csv`), cross-validation (`06_ANALYSIS/replication_summary.csv`, `06_ANALYSIS/cross_tool_comparison.csv`), serta hardening skrip sumber (`08_REPORT/SUBMISSION_MINGGU_06.md`).
- [ ] **Minggu 7 (Next):** Analisis statistik dan minimal 4 visualisasi.
- [ ] **Minggu 8:** Mini-paper ilmiah final (6–10 halaman) dan audit reproduksibilitas.

---

## Struktur Repositori (Format Standar Modul Operasional DF07)

```text
DF07_Kelompok07/
├── 00_README/           # Dokumentasi lingkungan, requirements, dan skrip eksperimen
│   ├── README.md
│   ├── environment.txt
│   ├── requirements.txt
│   ├── research_contract.md
│   ├── pre_registration.md
│   ├── generate_sources.py
│   ├── validate_sources.py
│   ├── make_corruption.py
│   ├── validate_corruption.py
│   ├── detect_file_magic.py
│   ├── check_pillow.py
│   ├── repair_headers.py
│   ├── validate_repair.py
│   ├── build_level_containers.py
│   ├── run_photorec_and_fidentify.py
│   ├── run_week6_replication.py
│   ├── run_week6_photorec_rep.py
│   └── finalize_week6_data.py
├── 01_SOURCE/           # 45 file citra baseline ground truth (READ-ONLY)
│   ├── JPEG_01.jpg .. JPEG_15.jpg
│   ├── PNG_01.png .. PNG_15.png
│   └── BMP_01.bmp .. BMP_15.bmp
├── 02_GROUND_TRUTH/     # Manifes hash SHA-256, byte awal ground truth, & CoC
│   ├── source_manifest.csv
│   ├── corruption_manifest.csv
│   └── chain_of_custody.csv
├── 03_WORKING_COPY/     # 270 berkas korup per level (L01..L32)
├── 04_TOOL_OUTPUT/      # Output berkas hasil repair (`repaired/L01..L32/`) & carving
├── 05_RAW_RESULTS/      # Raw output, timing log (*_time.txt), log eksekusi, & master CSV
├── 06_ANALYSIS/         # Tabel before/after (`repair_results.csv`) & analisis lanjutan
├── 07_SCREENSHOTS/      # Screenshot hex/OS viewer & verifikasi render piksel
└── 08_REPORT/           # Berkas submission mingguan (M1..M5)
```

---

## Panduan Menjalankan Eksperimen Minggu 3-5

### 1. Persiapan Lingkungan
Pastikan Python 3.10+ serta CLI `file` tersedia, lalu pasang paket Python:
```bash
pip install -r 00_README/requirements.txt
```

### 2. Validasi Korupsi & Menjalankan Tahap Repair (Minggu 5)
```bash
python 00_README/validate_corruption.py
python 00_README/repair_headers.py
python 00_README/validate_repair.py
python 00_README/build_level_containers.py
python 00_README/run_photorec_and_fidentify.py --testdisk-dir "G:\Aplikasi\testdisk-7.2"
python 00_README/run_week6_replication.py --testdisk-dir "G:\Aplikasi\testdisk-7.2"
python 00_README/run_week6_photorec_rep.py --testdisk-dir "G:\Aplikasi\testdisk-7.2"   # Run as Administrator
python 00_README/finalize_week6_data.py
```
Skrip Minggu 5 akan memeriksa keutuhan `01_SOURCE/` (read-only), memulihkan 270 berkas ke `04_TOOL_OUTPUT/repaired/`, menguji ulang menggunakan CLI `file` dan `Pillow`, mencatat runtime (`*_time.txt`) + `week5_execution.log`, memperbarui `02_GROUND_TRUTH/chain_of_custody.csv`, dan menulis `06_ANALYSIS/repair_results.csv` serta `05_RAW_RESULTS/master_results_m5.csv`.

---

## Anggota Kelompok 7:
1. **Harri Supriadi** (2405547)
2. **Mohammad Mudrik Mujayyin** (2407142)
3. **Nadhif Arva Anargya** (2404336)
