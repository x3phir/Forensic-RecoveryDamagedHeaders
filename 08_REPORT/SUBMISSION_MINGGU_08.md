# LAPORAN SUBMISSION MINGGU 8
## Sub-Riset: DF07 — Deteksi dan Recovery File dengan Damaged Header
**Mata Kuliah:** Riset Forensik Digital (2026/2027)  
**Kelompok:** Kelompok 7 (Harri Supriadi, Mohammad Mudrik Mujayyin, Nadhif Arva Anargya)  
**Fokus Minggu 8:** Penyusunan Mini-Paper Ilmiah Final (Markdown & PDF), Audit Reproduksibilitas Menyeluruh, dan Finalisasi Paket Repositori Submission

---

### DAFTAR ISI DOKUMEN
1. **Ringkasan Eksekutif Minggu 8**
2. **Struktur & Ringkasan Mini-Paper Ilmiah Final (`MINI_PAPER_DF07_KELOMPOK07.pdf`)**
3. **Hasil Audit Reproduksibilitas & Konsistensi Final (16/16 PASS)**
4. **Temuan Audit & Perbaikan Pra-Submission**
5. **Panduan Replikasi Singkat (*Reproducibility Package*)**
6. **Daftar Artefak Final Minggu 8**
7. **Protokol Integritas & Log Chain of Custody (CoC)**

---

## 1. Ringkasan Eksekutif Minggu 8

Pada tahapan Minggu ke-8 (tahap final), Kelompok 7 menyelesaikan seluruh kebutuhan publikasi ilmiah dan verifikasi reproduksibilitas penuh sesuai Modul Bagian 7, 10, dan 12:
1. **Mini-Paper Ilmiah Final (MD & PDF — 19 Halaman):** Disusun pada `08_REPORT/MINI_PAPER_DF07_KELOMPOK07.md` dan dirender menjadi `08_REPORT/MINI_PAPER_DF07_KELOMPOK07.pdf` (Times New Roman single-column, 10 tabel, 4 grafik 300 DPI, 13 referensi APA 7th) dengan pemisahan tegas antara *Results* (angka terukur murni), *Discussion* (interpretasi), *Threats to Validity*, dan *Limitations*.
2. **Audit Reproduksibilitas Penuh (16/16 PASS):** Seluruh 45 berkas *baseline* (`validate_sources.py` → `EXIT 0`), 270 berkas korup (`validate_corruption.py` → `EXIT 0`), 35 file CSV (`0` parse error), 4.050 baris `master_results.csv`, 4 grafik, serta dokumentasi telah diaudit dan didokumentasikan pada `08_REPORT/REPRODUCIBILITY_AUDIT_WEEK_08.md`.
3. **Sinkronisasi Dokumentasi & Skrip Builder:** `README.md` (root) dan `00_README/README.md` telah disinkronkan 100% identik (SHA-256 cocok), dilengkapi skrip deterministik `generate_week7_analysis.py` dan `build_mini_paper_pdf.py`.

---

## 2. Struktur & Ringkasan Mini-Paper Ilmiah Final

Judul: **Ground-Truth Evaluation of Signature-Based Detection, Image Parsing, and Header Repair on Damaged-Header Digital Images**

| Bagian Mini-Paper | Cakupan Isi Utama |
| :--- | :--- |
| **Title, Authors, Abstract & Kata kunci** | Ringkasan masalah, metode, dataset (45 sumber, 270 korup, 4.050 observasi), temuan utama, dan batasan |
| **1. Introduction (`1.1`–`1.6`)** | Latar belakang, *problem statements*, konteks forensik, *research gap*, RQ1–RQ3, dan 4 kontribusi |
| **2. Related Work (`2.1`–`2.4`)** | Struktur header citra, deteksi signature & *file carving*, validasi tool (NIST CFTT), dan reproduksibilitas |
| **3. Method (`3.1`–`3.10`)** | Desain eksperimen, lingkungan & versi tool terkunci, dataset, model korupsi, CoC, matriks 4.050 run, kriteria, & metrik |
| **4. Results (`4.1`–`4.6`)** | Validasi *baseline*/korupsi, hasil pra-repair (Gambar 1), pasca-repair (Gambar 2), *paired comparison*, *error analysis* & *sector alignment* (Gambar 4), serta *reproducibility* & *runtime* (Gambar 3) |
| **5. Discussion (`5.1`–`5.4`)** | Jawaban terstruktur RQ1, RQ2, RQ3, analisis fenomena 512-byte *sector alignment*, dan 4 implikasi forensik |
| **6. Threats to Validity (`6.1`–`6.4`)** | *Internal*, *external*, *construct*, dan *reproducibility threats* beserta mitigasinya |
| **7. Limitations (`7.1`–`7.4`)** | Batasan dataset sintetik, pola *zero-overwrite* offset 0, ketergantungan *ground truth*, dan generalisasi |
| **Conclusion, Reproducibility Package & References** | Kesimpulan forensik *bounded*, tabel perintah replikasi minimal, dan 13 referensi terverifikasi APA 7th |

---

## 3. Hasil Audit Reproduksibilitas & Konsistensi Final

Ringkasan hasil verifikasi dari `08_REPORT/REPRODUCIBILITY_AUDIT_WEEK_08.md`:
- **Baseline (`01_SOURCE/`):** 45/45 berkas (15 JPEG, 15 PNG, 15 BMP) terverifikasi SHA-256 identik dengan `source_manifest.csv` (`EXIT 0`).
- **Korupsi (`03_WORKING_COPY/`):** 270/270 berkas terverifikasi tepat `0x00` pada `0..N-1` dan identik dengan sumber pada `N..EOF` (`EXIT 0`).
- **Master CSV (`05_RAW_RESULTS/master_results.csv`):** 4.050 baris × 25 kolom kanonik, 4.050 `case_id` unik, 0 error pada seluruh 35 berkas CSV di repositori.
- **Replikasi & Konsistensi:** 100% *reproducibility rate* (`R1=R2=R3`) pada 5 perangkat; seluruh angka konsisten di seluruh `README`, manifes, raw results, master CSV, 4 grafik, dan mini-paper.
- **Kebersihan Paket:** 0 berkas sensitif, credential, malware, atau file sementara.

---

## 4. Temuan Audit & Perbaikan Pra-Submission

1. **Koreksi batang PhotoRec CV pada Gambar 2:** Diperbaiki dari `100% (270/270)` menjadi `2,2% (6/270)*` (6/6 kontainer berhasil meng-carve `BMP_01.bmp` di offset 0) disertai catatan kaki *512-byte sector alignment*.
2. **Perbaikan tumpang-tindih legenda:** Legenda pada Gambar 2 dan Gambar 3 dipindahkan ke atas plot agar tidak menutupi label data.
3. **Penambahan skrip regenerasi otomatis:** Ditambahkan `00_README/generate_week7_analysis.py` dan `00_README/build_mini_paper_pdf.py`.
4. **Standardisasi laporan mingguan & sinkronisasi README:** Seluruh laporan `SUBMISSION_MINGGU_01.md` s.d. `SUBMISSION_MINGGU_08.md` diseragamkan mengikuti template Minggu 2–3, dan `README.md` serta `00_README/README.md` disinkronkan identik per byte.

---

## 5. Panduan Replikasi Singkat (*Reproducibility Package*)

```bash
pip install -r 00_README/requirements.txt
python 00_README/validate_sources.py
python 00_README/validate_corruption.py
python 00_README/repair_headers.py
python 00_README/validate_repair.py
python 00_README/generate_week7_analysis.py
python 00_README/build_mini_paper_pdf.py
```

---

## 6. Daftar Artefak Final Minggu 8

- **Mini-Paper Ilmiah Final:** `08_REPORT/MINI_PAPER_DF07_KELOMPOK07.md`, `08_REPORT/MINI_PAPER_DF07_KELOMPOK07.pdf` (1.591.864 byte, SHA-256 `db7a7163bfb8f40c`)
- **Laporan Audit Reproduksibilitas:** `08_REPORT/REPRODUCIBILITY_AUDIT_WEEK_08.md`
- **Laporan Progress Lengkap M1–M8:** `08_REPORT/SUBMISSION_MINGGU_01.md` s.d. `SUBMISSION_MINGGU_08.md`
- **Skrip Analisis & Builder PDF:** `00_README/generate_week7_analysis.py`, `00_README/build_mini_paper_pdf.py`
- **README Tersinkronisasi:** `README.md` & `00_README/README.md` (SHA-256 identik `2F030EFA04F37645...`)

---

## 7. Protokol Integritas & Log Chain of Custody (CoC)

Seluruh artefak final Minggu 8 beserta *hash* SHA-256 dan hasil koreksi audit telah dicatat pada `02_GROUND_TRUTH/chain_of_custody.csv` (`W7-W8-AUDIT` dan `DOC-M8-PAPER`). Repositori berada pada status **100% PASS** dan siap diunggah sebagai paket submission final DF07 Kelompok 7.
