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
- Eksekusi yang terhenti di tengah jalan karena error sistem (seperti Windows UAC permission block pada PhotoRec atau memori penuh) **tidak boleh dihapus** dari log.
- Eksekusi tersebut akan tetap dicatat dalam file log dan Master CSV dengan nilai parameter `notes` berisi pesan error lengkap (misalnya: "[WinError 740] elevation required").
- Data yang gagal tersebut akan dikecualikan dari perhitungan metrik deteksi (karena gagal dieksekusi), tetapi masuk dalam laporan hambatan teknis.

## 5. Matriks Skenario (Experimental Matrix)
| Format | Tingkat Korupsi (Byte) | Minimal Source Images | Total Kasus (Corrupted) |
|--------|------------------------|-----------------------|-------------------------|
| JPEG   | 1, 2, 4, 8, 16, 32     | 15                    | 90                      |
| PNG    | 1, 2, 4, 8, 16, 32     | 15                    | 90                      |
| BMP    | 1, 2, 4, 8, 16, 32     | 15                    | 90                      |
| **Total** |                     | **45**                | **270**                 |

## 6. Data Dictionary (Kamus Data CSV)
Kolom berikut akan membentuk `master_results.csv`:
| Field | Tipe Data | Deskripsi |
|-------|-----------|-----------|
| `student_id` | String | DF07 |
| `case_id` | String | ID unik, format: DF07-[FORMAT]-L[BYTE]-[RUN] (cth: DF07-JPEG_01-L04-R2) |
| `scenario` | String | Kode kondisi eksperimen (cth: L01, L16) |
| `tool` | String | Nama alat dan versi (cth: python-magic 0.4.27, PhotoRec 7.2, Pillow 10.x) |
| `evidence_type` | String | Format file gambar target (JPEG, PNG, BMP) |
| `ground_truth_id` | String | Nama file sumber asli (cth: JPEG_01.jpg) |
| `ground_truth` | String | Kondisi yang diharapkan dari file (Format asli) |
| `detected` | Integer | 1 jika format terdeteksi benar, 0 jika gagal |
| `opens_before` | Integer | 1 jika file bisa dibuka sebelum repair, 0 jika tidak |
| `repair_attempted` | Integer | 1 jika prosedur repair diujikan pada file ini, 0 jika tidak |
| `opens_after` | Integer | 1 jika file bisa dibuka setelah repair, 0 jika tidak |
| `hash_after_repair_match` | Integer | 1 jika SHA256 repair identik dengan baseline, 0 jika beda |
| `runtime_sec` | Float | Durasi eksekusi dalam detik per run |
| `notes` | String | Catatan error atau anomali jika terjadi kegagalan sistem |
