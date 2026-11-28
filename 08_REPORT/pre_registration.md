# PRE-REGISTRATION EKSPERIMEN
**Sub-riset:** DF07 - Deteksi dan Recovery File dengan Damaged Header

## 1. Research Questions (RQ) & Metrik Utama
1. **RQ1:** Pada tingkat kerusakan header berapa JPEG/PNG/BMP mulai gagal diidentifikasi atau dibuka?
   - **Metrik:** `first_failure_threshold` dan `majority_failure_threshold`.
2. **RQ2:** Apakah signature-based tool dan image parser memiliki threshold kegagalan yang berbeda?
   - **Metrik:** Komparasi Detection Rate (via file command/PhotoRec) vs Openability Rate (via Pillow).
3. **RQ3:** Seberapa efektif repair sederhana ketika ground truth header tersedia?
   - **Metrik:** Repair Success Rate dan Hash Match Rate.

## 2. Aturan Evaluasi (True Positive / False Positive)
- **Deteksi Tipe File:** Dinyatakan `TP (Success)` jika output tool (magic/PhotoRec) mendeteksi format dengan benar sesuai ground truth. Dinyatakan `FN (Failure)` jika file tidak dikenali atau salah dikenali.
- **Openability:** Dinyatakan `Success` jika parser (Pillow) berhasil membuka dan me-render gambar tanpa throw error.
- **Exact Repair:** Dinyatakan `Success` jika SHA-256 hasil perbaikan identik 100% dengan SHA-256 baseline/ground truth awal.

## 3. Aturan Kasus dan Replikasi
- **Jumlah Kasus Target:** 45 source images (15 JPEG, 15 PNG, 15 BMP) × 6 level kerusakan (1, 2, 4, 8, 16, 32 byte) = **270 corrupted files**.
- **Replikasi:** Setiap pengujian tool (deteksi, parser, dan repair) akan diulang sebanyak **3 kali iterasi independen (R1, R2, R3)** untuk mengukur stabilitas runtime dan reproducibility.

## 4. Kriteria Excluded / Failed Run
- Sesuai `00_README/research_contract.md` §8–9, **tidak ada kasus yang dikecualikan a priori**.
- Eksekusi yang terhenti atau gagal karena error sistem (misalnya crash tool, file tidak terbaca, atau error permission) **tidak boleh dihapus** dari log atau CSV.
- Failed run tetap dicatat pada `notes` beserta pesan error lengkap, tool, versi, dan timestamp, tetap dihitung dalam analisis reproducibility (`reproducibility_rate`), dan hanya dikecualikan dari metrik akurasi bila crash terjadi sebelum output dihasilkan (dengan penyesuaian denominator yang didokumentasikan).

## 5. Matriks Skenario (Experimental Matrix)
| Format | Tingkat Korupsi (Byte) | Minimal Source Images | Total Kasus (Corrupted) |
|--------|------------------------|-----------------------|-------------------------|
| JPEG   | 1, 2, 4, 8, 16, 32     | 15                    | 90                      |
| PNG    | 1, 2, 4, 8, 16, 32     | 15                    | 90                      |
| BMP    | 1, 2, 4, 8, 16, 32     | 15                    | 90                      |
| **Total** |                     | **45**                | **270**                 |

## 6. Format `case_id` & Data Dictionary Kanonik (Modul §3.2, §6.G, §8.1)
Format `case_id` tunggal yang berlaku di seluruh CSV hasil (Minggu 4–8):
- `DF07-{FORMAT}-{ID}-{LEVEL}-R{RUN}-{TOOL}`
- Contoh: `DF07-JPEG-01-L04-R1-file`, `DF07-PNG-05-L16-R2-pillow`, `DF07-BMP-12-L32-R1-repair`.

Kolom berikut membentuk `master_results.csv` (menggabungkan seluruh field wajib Modul Bagian 6.G dan 8.1, tanpa merged cell):

| Field | Tipe Data | Sumber Modul | Nilai / Deskripsi |
|-------|-----------|:------------:|-------------------|
| `student_id` | String | §8.1 | `DF07` |
| `case_id` | String | §3.2, §6.G, §8.1 | `DF07-{FORMAT}-{ID}-{LEVEL}-R{RUN}-{TOOL}` (unik per baris) |
| `scenario` | String | §8.1 | Kode kondisi (`L01`, `L02`, `L04`, `L08`, `L16`, `L32`) |
| `source_id` | String | §6.G | Nama file sumber baseline di `source_manifest.csv` (cth: `JPEG_01.jpg`) |
| `file_type` | String | §6.G | Format file target (`JPEG`, `PNG`, `BMP`) |
| `evidence_type` | String | §8.1 | Format evidence (`JPEG`, `PNG`, `BMP`) |
| `corruption_bytes` | Integer | §6.G | Jumlah byte awal yang ditimpa (`1`, `2`, `4`, `8`, `16`, `32`) |
| `corruption_offset` | String | §6.G | Rentang offset byte yang dirusak (`0-0`, `0-1`, `0-3`, `0-7`, `0-15`, `0-31`) |
| `tool` | String | §6.G, §8.1 | Nama dan versi tool (cth: `file 5.45`, `python-magic 0.4.14`, `Pillow 12.2.0`, `PhotoRec 7.2`, `repair_headers.py 1.0`) |
| `ground_truth_id` | String | §8.1 | ID/nama file ground truth (`JPEG_01.jpg` s.d. `BMP_15.bmp`) |
| `ground_truth` | String | §8.1 | Kelas target ground truth (`JPEG`, `PNG`, `BMP`) |
| `identified_type` | String | §6.G | Tipe/MIME yang dilaporkan detector (atau `NA` pada run repair murni) |
| `detected` | Integer | §8.1 | `1` jika deteksi sesuai `ground_truth`, `0` jika gagal/salah, `NA` jika tidak relevan |
| `tp` | Integer | §8.1 | `1` atau `0` (True Positive) |
| `fp` | Integer | §8.1 | `1` atau `0` (False Positive) |
| `tn` | Integer | §8.1 | `1` atau `0` (True Negative) |
| `fn` | Integer | §8.1 | `1` atau `0` (False Negative) |
| `opens_before` | Integer | §6.G | `1` jika dapat dibuka sebelum repair, `0` jika tidak |
| `repair_attempted` | Integer | §6.G | `1` jika prosedur repair dijalankan pada file ini, `0` jika tidak |
| `opens_after` | Integer | §6.G | `1` jika dapat dibuka setelah repair, `0` jika tidak (`NA` pada run pre-repair) |
| `hash_after_repair_match` | Integer | §6.G | `1` jika SHA-256 pasca-repair sama dengan SHA-256 original, `0` jika berbeda |
| `sha256_before` | String | §8.1 | SHA-256 input sebelum aksi tool (working copy terkorupsi) |
| `sha256_after` | String | §8.1 | SHA-256 output setelah repair/ekstraksi (atau sama dengan `sha256_before` untuk read-only scan) |
| `runtime_sec` | Float | §6.G, §8.1 | Durasi proses dalam detik (`*_time.txt` / `time.perf_counter()`) |
| `notes` | String | §8.1 | Pesan error, exception, atau observasi penting |
