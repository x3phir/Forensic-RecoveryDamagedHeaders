# LAPORAN SUBMISSION MINGGU 1
## Sub-Riset: DF07 — Deteksi dan Recovery File dengan Damaged Header
**Mata Kuliah:** Riset Forensik Digital (2026/2027)  
**Kelompok:** Kelompok 7 (Harri Supriadi, Mohammad Mudrik Mujayyin, Nadhif Arva Anargya)  
**Fokus Minggu 1:** Mini Proposal Riset, Identifikasi Research Questions (RQ1–RQ3), Tinjauan Literatur (13 Referensi), dan Verifikasi Awal Instalasi Tools

---

### DAFTAR ISI DOKUMEN
1. **Ringkasan Eksekutif Minggu 1**
2. **Rumusan Masalah & Research Questions (RQ1–RQ3)**
3. **Ringkasan Tinjauan Literatur (`08_REPORT/literature_matrix.md`)**
4. **Verifikasi Awal Lingkungan & Instalasi Tools (`00_README/environment.txt`)**
5. **Rencana Tahapan Eksperimen (Roadmap Minggu 2–8)**
6. **Daftar Artefak Output Minggu 1**
7. **Protokol Integritas & Etika Riset**

---

## 1. Ringkasan Eksekutif Minggu 1

Pada tahapan Minggu ke-1, Kelompok 7 menetapkan fondasi konseptual, metodologis, dan lingkungan teknis untuk sub-riset **DF07 — Deteksi dan Recovery File dengan Damaged Header**:
1. **Mini Proposal Riset:** Disusun lengkap pada `08_REPORT/mini_proposal.md` yang mencakup latar belakang forensik kerusakan header citra (JPEG, PNG, BMP), *problem statement*, *research gap*, metodologi eksperimen terkontrol, serta batasan ruang lingkup.
2. **Matriks Literatur Terverifikasi (13 Referensi):** Memenuhi target modul (10–15 artikel) pada `08_REPORT/literature_matrix.md`, seluruhnya tersitasi di tubuh proposal dan terverifikasi arsip sumbernya.
3. **Verifikasi Awal Tools & Lingkungan:** Seluruh perangkat inti (`Python 3.11.9`, `Pillow 11.3.0`, `pandas 3.0.3`, `matplotlib 3.11.0`, `python-magic-bin 0.4.14`, CLI `file 5.46`, `xxd`, dan `TestDisk/PhotoRec 7.2`) telah dipasang dan diverifikasi pada `00_README/environment.txt`.

---

## 2. Rumusan Masalah & Research Questions (RQ1–RQ3)

Penelitian ini merumuskan tiga pertanyaan penelitian utama:
- **RQ1:** Pada tingkat kerusakan header berapa berkas JPEG, PNG, dan BMP mulai gagal diidentifikasi oleh perangkat berbasis *signature* atau gagal dibuka oleh *image parser*?
- **RQ2:** Apakah perangkat berbasis *signature* (`file`/libmagic, `fidentify`, `PhotoRec`) dan *image parser* (`Pillow`) memiliki ambang batas kegagalan (*failure threshold*) yang berbeda untuk masukan korup yang sama?
- **RQ3:** Seberapa efektif prosedur perbaikan header sederhana (*transparent header repair*) ketika byte asli dari *ground truth* tersedia?

---

## 3. Ringkasan Tinjauan Literatur (`08_REPORT/literature_matrix.md`)

Sebanyak **13 referensi terverifikasi** dikelompokkan ke dalam 6 kategori tematik yang selaras dengan RQ1–RQ3:

| Kategori Tematik | ID Referensi | Sumber Utama |
| :--- | :---: | :--- |
| A. Prinsip forensik digital & standar bukti | R03, R08, R09, R11 | Casey (2011), ISO/IEC 27037 (2012), Maras (2014), Palmer (2001) |
| B. File system, file header, & signature | R01, R02 | Carrier (2005), Carrier / TSK Docs (2021) |
| C. File carving & recovery | R04, R05, R06, R13 | Courrejou & Garfinkel (2011), Garfinkel (2007), Garfinkel et al. (2010), Richard & Roussev (2005) |
| D. Validasi tool forensik | R04, R10 | Courrejou & Garfinkel (2011), NIST CFTT (2024) |
| E. Parser & openability | R07, R12 | Grenier / PhotoRec Docs (2020), Pillow Docs (2024) |
| F. Damaged/corrupted file recovery | R04, R05, R06 | Courrejou & Garfinkel (2011), Garfinkel (2007), Garfinkel et al. (2010) |

---

## 4. Verifikasi Awal Lingkungan & Instalasi Tools

Hasil pemeriksaan lingkungan pada tanggal `2026-10-07` (`00_README/environment.txt`):

| Komponen | Versi Terverifikasi | Status |
| :--- | :--- | :---: |
| Sistem Operasi | Microsoft Windows 11 Home (Build 10.0.26200, AMD64) | Terverifikasi |
| Python & pip | Python `3.11.9`, `pip 25.2` | Terverifikasi |
| Pustaka Python | `Pillow 11.3.0`, `pandas 3.0.3`, `matplotlib 3.11.0`, `python-magic-bin 0.4.14` | Terverifikasi |
| File Type Detector | CLI `file 5.46` (Git Bash/MSYS) & `libmagic` | Terverifikasi |
| Hex Viewer | `xxd` (2024-12-07) | Terverifikasi |
| Forensic Carving Suite | `TestDisk / PhotoRec 7.2` (`photorec_win.exe`, `fidentify_win.exe`) | Terverifikasi |

---

## 5. Rencana Tahapan Eksperimen (Roadmap Minggu 2–8)

1. **Minggu 2:** Experimental design matrix, data dictionary 25 kolom, dan *pre-registration*.
2. **Minggu 3:** Pembangkitan 45 citra sintetis *baseline*, manifes SHA-256, dan *pilot study* 5 kasus.
3. **Minggu 4:** Injeksi korupsi skala penuh (270 berkas) dan deteksi pra-repair tahap 1.
4. **Minggu 5:** *Transparent header repair* (270 berkas), validasi ulang, `.dd` containers, dan *issue log*.
5. **Minggu 6:** Replikasi 3× (`R1`–`R3`), validasi silang lintas tool, dan finalisasi `master_results.csv`.
6. **Minggu 7:** Analisis statistik, perhitungan ambang batas, dan pembuatan minimal 4 visualisasi.
7. **Minggu 8:** Penyusunan mini-paper ilmiah final dan audit reproduksibilitas penuh.

---

## 6. Daftar Artefak Output Minggu 1

- **Mini Proposal Riset:** `08_REPORT/mini_proposal.md`
- **Matriks Literatur (13 Referensi):** `08_REPORT/literature_matrix.md`
- **Catatan Lingkungan & Versi Tool:** `00_README/environment.txt`, `00_README/requirements.txt`
- **Kontrak Riset Awal:** `00_README/research_contract.md`

---

## 7. Protokol Integritas & Etika Riset

- Seluruh dataset uji dirancang menggunakan **citra sintetis** buatan lokal tanpa melibatkan data pribadi nyata, berkas milik pihak lain, maupun perangkat lunak berbahaya (*malware*).
- Seluruh manipulasi di minggu-minggu berikutnya akan dilakukan hanya pada salinan kerja (`03_WORKING_COPY/`), sementara berkas sumber asli (`01_SOURCE/`) dijaga bersifat *read-only* dengan catatan *hash* SHA-256.
