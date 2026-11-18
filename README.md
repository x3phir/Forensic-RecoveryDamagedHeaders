# DF07: Deteksi dan Recovery File dengan Damaged Header
**Sub-Riset Forensik Digital (2026/2027) — Kelompok 7**

Repositori ini memuat implementasi eksperimen digital forensik terkontrol untuk menguji ketahanan alat deteksi signature dan image parser terhadap kerusakan header pada format JPEG, PNG, dan BMP, serta efektivitas transparent header repair berbasis ground truth.

---

## Status Progres Proyek: Minggu 4 (Sesuai Timeline)

Tahapan yang telah diselesaikan hingga **Minggu 4**:
- [x] **Minggu 1:** Mini proposal, identifikasi Research Questions (RQ1–RQ3), dan tinjauan literatur 10–15 referensi (`08_REPORT/mini_proposal.md`, `literature_matrix.md`).
- [x] **Minggu 2:** Experimental design matrix, data dictionary, dan pre-registration (`08_REPORT/SUBMISSION_MINGGU_02.md`).
- [x] **Minggu 3:** Pembuatan dataset baseline 45 citra sintetis (`01_SOURCE/`), pencatatan ground-truth hash SHA-256 (`02_GROUND_TRUTH/source_manifest.csv`), dan pelaksanaan **Pilot Study (5 kasus sampel)** (`08_REPORT/SUBMISSION_MINGGU_03.md`, `05_RAW_RESULTS/pilot_study_results.csv`).
- [x] **Minggu 4:** Eksperimen utama tahap 1 (Injeksi korupsi 270 berkas di `03_WORKING_COPY/`, validasi biner beralgoritma zero-overwrite, uji deteksi pra-repair libmagic & Pillow, serta raw result CSV) (`08_REPORT/SUBMISSION_MINGGU_04.md`).
- [ ] **Minggu 5 (Next):** Eksperimen utama tahap 2 (Prosedur transparent header repair berbasis ground-truth & validasi pemulihan).
- [ ] **Minggu 6:** Replikasi 3x (R1, R2, R3) dan validasi silang.
- [ ] **Minggu 7:** Analisis statistik dan minimal 4 visualisasi.
- [ ] **Minggu 8:** Mini-paper ilmiah final (6–10 halaman) dan audit reproduksibilitas.

---

## Struktur Repositori (Format Standar Modul Operasional DF07)

```text
DF07_Kelompok07/
├── 00_README/           # Dokumentasi lingkungan, requirements, dan skrip generator
│   ├── README.md
│   ├── environment.txt
│   ├── requirements.txt
│   ├── research_contract.md
│   ├── pre_registration.md
│   ├── generate_sources.py
│   ├── validate_sources.py
│   └── make_corruption.py
├── 01_SOURCE/           # 45 file citra baseline ground truth (READ-ONLY)
│   ├── JPEG_01.jpg .. JPEG_15.jpg
│   ├── PNG_01.png .. PNG_15.png
│   └── BMP_01.bmp .. BMP_15.bmp
├── 02_GROUND_TRUTH/     # Manifes hash SHA-256 dan byte awal ground truth
│   └── source_manifest.csv
├── 03_WORKING_COPY/     # Direktori kerja korupsi per level (disiapkan untuk Minggu 4)
│   ├── L01/ .. L32/
├── 04_TOOL_OUTPUT/      # Output wadah carving (disiapkan)
├── 05_RAW_RESULTS/      # Hasil mentah log & evaluasi pilot study 5 kasus
│   └── pilot_study_results.csv
├── 06_ANALYSIS/         # Analisis data & grafik (tahap selanjutnya)
├── 07_SCREENSHOTS/      # Screenshot log eksekusi
└── 08_REPORT/           # Berkas submission mingguan
    ├── literature_matrix.md
    ├── mini_proposal.md
    ├── SUBMISSION_MINGGU_02.md
    └── SUBMISSION_MINGGU_03.md
```

---

## Panduan Menjalankan Eksperimen Minggu 3 (Baseline & Pilot)

### 1. Persiapan Lingkungan
Pastikan Python 3.10+ telah terpasang:
```bash
pip install -r 00_README/requirements.txt
```

### 2. Validasi Dataset Baseline & Ground Truth
Dataset baseline 45 citra sintetis dapat divalidasi keutuhannya:
```bash
python 00_README/validate_sources.py
```
Skrip ini akan memeriksa:
- Keberadaan 45 berkas (15 JPEG, 15 PNG, 15 BMP)
- Integritas hash SHA-256 terhadap `02_GROUND_TRUTH/source_manifest.csv`
- Header signature 64 byte awal
- Kemampuan buka (*openability*) oleh Pillow

---

## Anggota Kelompok 7:
1. **Harri Supriadi** (2405547)
2. **Mohammad Mudrik Mujayyin** (2407142)
3. **Nadhif Arva Anargya** (2404336)
