# Deteksi dan Pemulihan File Citra Digital dengan Kerusakan Header: Evaluasi Komparatif Berbasis Signature, Parser, dan Rekonstruksi Ground-Truth

**Kode Proyek:** DF07 — Detection and Recovery of Files with Damaged Headers  
**Repositori Eksperimen:** `Forensic-RecoveryDamagedHeaders`  
**Penyusun:** Harri Supriadi (2405547), Mohammad Mudrik Mujayyin (2407142), Nadhif Arva Anargya (2404336)

---

## Abstrak

Kerusakan pada bagian awal berkas (*header corruption*) merupakan salah satu kendala umum dalam investigasi forensik digital akibat *bad sector*, kegagalan penulisan media penyimpanan, maupun penghapusan selektif. Penelitian ini mengevaluasi ambang batas kegagalan (*failure threshold*) perangkat forensik berbasis *signature* (`file 5.45`, `fidentify 7.2`, dan `PhotoRec 7.2`) serta *image parser* (`Pillow 12.2.0`), sekaligus mengukur efektivitas rekonstruksi header berbasis *ground truth* (`repair_headers.py 1.0`). Eksperimen terkendali dilakukan terhadap **270 berkas uji** yang diturunkan dari **45 citra sumber sintetik** (masing-masing 15 berkas untuk format **JPEG**, **PNG**, dan **BMP**) dengan enam tingkat penimpaan byte nol (`0x00`) mulai dari offset 0 (`L01`: 1 byte hingga `L32`: 32 byte). Hasil pengujian di seluruh 270 kasus menunjukkan bahwa seluruh perangkat pendeteksi dan *parser* mengalami kegagalan total (**0% terdeteksi, 0% dapat dibuka**) sejak tingkat kerusakan terendah **L01 (1 byte)**, sehingga baik *First-Failure Threshold* maupun *Majority-Failure Threshold* berada pada `L01` untuk ketiga format. Sebaliknya, metode *header repair* menggunakan referensi *ground truth* berhasil mencapai **100% pemulihan fungsional** dan **100% *exact repair*** (kecocokan *hash* SHA-256 identik) di seluruh tingkat kerusakan hingga `L32`, dengan tingkat reproduksibilitas **100%** di tiga kali replikasi (`R1–R3`).

---

## 1. Pendahuluan

Dalam proses akuisisi dan analisis bukti digital, integritas struktur berkas sangat menentukan apakah sebuah barang bukti dapat dikenali oleh sistem operasi maupun dibuka oleh perangkat lunak pemeriksa. Berkas citra digital bergantung pada urutan byte penanda awal (*magic bytes* atau *file signature*) serta struktur metadata header untuk mendefinisikan tipe berkas dan parameter dekode piksel. Ketika sektor awal media penyimpanan mengalami kerusakan, berkas sering kali kehilangan identitas formatnya dan diklasifikasikan sebagai data mentah (*raw data*) meskipun bagian *payload* citra masih utuh.

Berdasarkan kerangka studi kasus **DF07**, penelitian ini merumuskan tiga pertanyaan penelitian (*Research Questions*):

1. **RQ1:** Pada tingkat kerusakan header berapa berkas JPEG, PNG, dan BMP mulai gagal diidentifikasi oleh perangkat berbasis *signature* atau gagal dibuka oleh *image parser*?
2. **RQ2:** Apakah perangkat berbasis *signature* (`file`, `fidentify`, `PhotoRec`) dan *image parser* (`Pillow`) memiliki ambang batas kegagalan yang berbeda untuk masukan korup yang sama?
3. **RQ3:** Seberapa efektif perbaikan header sederhana (*header repair*)—dengan memulihkan byte asli dari referensi *ground truth*—dalam mengembalikan identifikasi berkas, keterbukaan citra (*openability*), dan integritas identik per byte (*byte-identical integrity*)?

---

## 2. Landasan Teori dan Struktur Header Citra

Setiap format citra yang diuji memiliki struktur header yang berbeda pada 32 byte pertamanya:

* **JPEG (ISO/IEC 10918-1):** Diawali penanda *Start of Image* (`FF D8`) diikuti segmen aplikasi `APP0` (`FF E0`) beserta panjang segmen dan pengenal ASCII `JFIF\0` (`4A 46 49 46 00`) pada offset 0–10. Penimpaan 1 byte pertama (`0xFF` menjadi `0x00`) langsung merusak penanda SOI.
* **PNG (ISO/IEC 15948):** Diawali *signature* tetap sepanjang 8 byte (`89 50 4E 47 0D 0A 1A 0A`) pada offset 0–7, yang langsung diikuti oleh *chunk* kritis `IHDR` (offset 8–32) yang menyimpan informasi lebar, tinggi, *bit depth*, dan tipe warna citra.
* **BMP (Windows Bitmap):** Diawali *bitmap file header* sepanjang 14 byte dengan *magic bytes* ASCII `BM` (`42 4D`) pada offset 0–1, diikuti ukuran berkas dan offset data piksel, kemudian *DIB header* (`BITMAPINFOHEADER` 40 byte) mulai offset 14.

---

## 3. Metodologi Eksperimen

### 3.1 Pembangkitan Dataset Sumber dan *Ground Truth*

Sebanyak **45 citra sumber bersih** dibangkitkan secara sintetik menggunakan *deterministic random seed* (`generate_sources.py`) untuk menjamin keterulangan eksperimen, terdiri atas **15 JPEG**, **15 PNG**, dan **15 BMP** yang disimpan pada direktori `01_SOURCE/`. Sebelum modifikasi apa pun dilakukan, nilai *hash* kriptografis **SHA-256** setiap berkas sumber dicatat ke dalam `02_GROUND_TRUTH/source_manifest.csv` sebagai acuan integritas mutlak (*ground truth*).

### 3.2 Skenario Simulasi Kerusakan Header

Salinan dari setiap berkas sumber ditempatkan di `03_WORKING_COPY/` dan dirusak secara sistematis menggunakan skrip `make_corruption.py` dengan aturan tetap:

* **Offset awal:** `0` (awal berkas).
* **Nilai penimpa:** `0x00` (*zero-byte overwrite*).
* **Enam tingkat kerusakan:** `L01` (1 byte), `L02` (2 byte), `L04` (4 byte), `L08` (8 byte), `L16` (16 byte), dan `L32` (32 byte).

Kombinasi 45 berkas sumber dan 6 tingkat kerusakan menghasilkan **270 berkas uji korup** (`45 × 6`), sementara berkas asli di `01_SOURCE/` dijaga agar tidak pernah dimodifikasi. Untuk pengujian *file carving* menggunakan PhotoRec, berkas-berkas per level juga dikemas ke dalam citra disk mentah (`L01.dd` hingga `L32.dd`).

### 3.3 Perangkat Uji dan Protokol Replikasi

Eksperimen mengevaluasi lima komponen perangkat lunak dengan versi terkunci:

1. **`file 5.45`:** Utilitas identifikasi tipe berkas berbasis *magic number*.
2. **`fidentify 7.2`:** Utilitas identifikasi *signature* pendamping TestDisk/PhotoRec.
3. **`PhotoRec 7.2` (`photorec_win.exe`):** Perangkat *file carving* forensik pada kontainer `.dd`.
4. **`Pillow 12.2.0`:** Pustaka *image parser* Python untuk menguji keterbukaan dan validasi struktur citra.
5. **`repair_headers.py 1.0`:** Skrip rekonstruksi header yang menyalin ulang $N$ byte awal dari referensi *ground truth* yang bersesuaian.

Seluruh konfigurasi utama dijalankan sebanyak **3 kali replikasi independen (`R1`, `R2`, `R3`)**, menghasilkan **810 baris catatan eksekusi** per perangkat (`270 × 3`) untuk mengukur tingkat reproduksibilitas dan distribusi waktu eksekusi.

### 3.4 Definisi Keberhasilan dan Ambang Batas

* **Detection Success:** Perangkat melaporkan format yang tepat (JPEG, PNG, atau BMP); gagal jika dilaporkan sebagai `data`, `unknown`, atau format keliru.
* **Openability Success:** `Pillow` mampu membuka berkas tanpa *exception* dan melaporkan format yang sesuai dengan *ground truth*.
* **Functional Repair Success:** Berkas hasil perbaikan terdeteksi benar oleh `file` serta dapat dibuka tanpa galat oleh `Pillow`.
* **Exact Repair Success:** $\text{SHA-256}(\text{repaired}) = \text{SHA-256}(\text{source})$.
* **First-Failure & Majority-Failure Threshold:** Tingkat kerusakan terkecil di mana minimal 1 berkas gagal (*First-Failure*) dan lebih dari 50% berkas gagal (*Majority-Failure*) pada masing-masing kombinasi format $\times$ perangkat.

---

## 4. Hasil Eksperimen

### 4.1 Deteksi dan Keterbukaan Sebelum Perbaikan (RQ1 & RQ2)

Tabel 1 merangkum hasil identifikasi dan pembukaan berkas pada seluruh 270 berkas korup sebelum dilakukan proses perbaikan header.

*Tabel 1: Hasil Identifikasi dan Keterbukaan Berkas Sebelum Perbaikan Header*

| Format | Level Korup (Byte) | Jumlah Sampel | `file 5.45` Terdeteksi | `fidentify 7.2` Terdeteksi | `PhotoRec 7.2` Terpulihkan | `Pillow 12.2.0` Terbuka | Kesepakatan Antar-Tool (`before_all_agree`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **JPEG** | `L01` – `L32` (6 level) | 90 (15/level) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 90 / 90 (100% sepakat gagal) |
| **PNG** | `L01` – `L32` (6 level) | 90 (15/level) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 90 / 90 (100% sepakat gagal) |
| **BMP** | `L01` – `L32` (6 level) | 90 (15/level) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 90 / 90 (100% sepakat gagal) |
| **Total** | **Semua Level** | **270** | **0 (0%)** | **0 (0%)** | **0 (0%)** | **0 (0%)** | **270 / 270 (100%)** |

Berdasarkan hasil pengukuran pada Tabel 1, diperoleh ambang batas kegagalan untuk seluruh kombinasi format dan perangkat:

* **First-Failure Threshold:** **`L01` (1 byte)** untuk semua format (JPEG, PNG, BMP) dan semua perangkat (`file`, `fidentify`, `PhotoRec`, `Pillow`).
* **Majority-Failure Threshold:** **`L01` (1 byte)** untuk semua format dan semua perangkat (tingkat kegagalan langsung mencapai 100% atau 15/15 berkas sejak `L01`).

### 4.2 Efektivitas Rekonstruksi Header (RQ3)

Tabel 2 menunjukkan perbandingan kondisi berkas sebelum dan sesudah dijalankan `repair_headers.py 1.0` pada ke-270 berkas uji.

*Tabel 2: Hasil Pemulihan Berkas Setelah Rekonstruksi Header (`repair_headers.py 1.0`)*

| Format | Level Korup | Sampel | Terdeteksi (`file` & `fidentify`) | Terbuka (`Pillow`) | *Exact Repair* (`SHA-256` Identik) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **JPEG** | `L01` – `L32` | 90 | 90 / 90 (100%) | 90 / 90 (100%) | 90 / 90 (100%) |
| **PNG** | `L01` – `L32` | 90 | 90 / 90 (100%) | 90 / 90 (100%) | 90 / 90 (100%) |
| **BMP** | `L01` – `L32` | 90 | 90 / 90 (100%) | 90 / 90 (100%) | 90 / 90 (100%) |
| **Total** | **Semua Level** | **270** | **270 / 270 (100%)** | **270 / 270 (100%)** | **270 / 270 (100%)** |

### 4.3 Reproduksibilitas dan Kinerja Waktu Eksekusi

Hasil pengujian replikasi tiga kali (`R1`, `R2`, `R3`) dari `replication_summary.csv` disajikan pada Tabel 3.

*Tabel 3: Ringkasan Reproduksibilitas dan Distribusi Waktu Eksekusi (`R1–R3`)*

| Perangkat Uji | Kasus / Rep | Total Eksekusi (`R1–R3`) | Output Identik | Tingkat Reproduksibilitas | Median Runtime (detik) | IQR Runtime (detik) | Min – Max Runtime (detik) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `PhotoRec 7.2` | 270 | 810 | 270 / 270 | **100% (1,00)** | 2,070274 | 0,011778 | 2,057474 – 2,085524 |
| `Pillow 12.2.0` | 270 | 810 | 270 / 270 | **100% (1,00)** | 0,000584 | 0,000122 | 0,000449 – 0,126009 |
| `fidentify 7.2` | 270 | 810 | 270 / 270 | **100% (1,00)** | 0,060796 | 0,008317 | 0,050280 – 0,119754 |
| `file 5.45` | 270 | 810 | 270 / 270 | **100% (1,00)** | 0,068969 | 0,008207 | 0,061515 – 0,164247 |
| `repair_headers.py 1.0` | 270 | 810 | 270 / 270 | **100% (1,00)** | 0,000755 | 0,000233 | 0,000593 – 0,033758 |

---

## 5. Pembahasan

### 5.1 Sensitivitas Mutlak terhadap Byte Offset 0 (RQ1 & RQ2)

Temuan paling menonjol dalam eksperimen ini adalah **tidak adanya perbedaan ambang batas kegagalan** antara perangkat pendeteksi berbasis *signature* maupun *image parser* (`RQ2`): seluruhnya runtuh secara serentak pada **`L01` (1 byte)** (`RQ1`). Secara teknis, hal ini disebabkan oleh ketergantungan mutlak keempat perangkat pada *magic bytes* di posisi offset `0x00`:

* Pada **JPEG**, mengganti byte `0xFF` menjadi `0x00` menghilangkan penanda *Start of Image* (`FF D8`). Meskipun penanda segmen `D8 FF E0` dan string `JFIF` masih tersisa pada offset 1–9 pada level `L01`, baik `libmagic` (`file`), `fidentify`, `PhotoRec`, maupun dekoder `Pillow` menolak mengenali berkas karena penanda awal wajib di offset 0 tidak terpenuhi.
* Pada **PNG**, byte pertama `0x89` dirancang khusus sebagai byte non-ASCII untuk mendeteksi transmisi 7-bit; hilangnya byte ini pada `L01` langsung membatalkan validasi *8-byte PNG signature* sehingga *chunk* `IHDR` di belakangnya tidak pernah diparsing.
* Pada **BMP**, hilangnya karakter `'B'` (`0x42`) pada `L01` merusak pengenal dua-byte `'BM'`, menyebabkan berkas langsung diklasifikasikan sebagai `data` oleh `file` dan gagal melewati tahap pengecekan header pada `Pillow`.

### 5.2 Perbandingan File Carving vs. Rekonstruksi Header (RQ3)

Pengujian terhadap kontainer `.dd` menunjukkan bahwa perangkat *file carving* tradisional seperti `PhotoRec 7.2` gagal memulihkan satu pun berkas korup (`0/270`), namun berhasil memulihkan berkas dalam pengujian validasi silang ketika kontainer telah diperbaiki (`cross_val_repaired`). Hal ini menegaskan bahwa algoritma *carving* konvensional sangat bergantung pada keberadaan *header signature* utuh di awal klaster untuk memicu proses ekstraksi. Sebaliknya, ketika byte header awal dipulihkan dari referensi yang valid (`repair_headers.py`), seluruh struktur *chunk* dan *payload* citra (termasuk `IHDR` PNG dan *DIB header* BMP yang sempat tertimpa pada level `L16` hingga `L32`) kembali utuh sehingga menghasilkan **100% *exact repair*** dengan *hash* SHA-256 yang identik.

### 5.3 Reproduksibilitas dan Efisiensi Komputasi

Tingkat reproduksibilitas **100%** di seluruh 810 eksekusi replikasi menunjukkan bahwa seluruh alur kerja bersifat deterministik. Dari sisi efisiensi waktu, pemrosesan tingkat pustaka/skrip Python (`Pillow` dengan median `0,58 ms` dan `repair_headers.py` dengan median `0,76 ms`) jauh lebih cepat dibandingkan pemanggilan proses eksternal CLI (`fidentify` `60,80 ms` dan `file` `68,97 ms`) maupun pemindaian kontainer blok (`PhotoRec` `2,07 detik`).

---

## 6. Batasan Penelitian (*Limitations*)

1. **Ketersediaan Referensi *Ground Truth*:** Metode `repair_headers.py` dalam eksperimen ini menggunakan byte header dari berkas sumber yang sesuai sebagai *baseline* terkendali. Dalam skenario forensik dunia nyata di mana berkas asli tidak tersedia, rekonstruksi *blind header* untuk level kerusakan `L16`–`L32` memerlukan estimasi parameter metadata (seperti resolusi gambar dan tabel kuantisasi/Huffman) dari berkas pembanding yang diambil dari perangkat/kamera yang sama.
2. **Pola Kerusakan Terlokalisasi:** Simulasi kerusakan dibatasi pada penimpaan byte nol (`0x00`) secara berurutan mulai offset `0` hingga maksimal `32` byte, serta hanya menggunakan citra sintetik berdimensi seragam tanpa melibatkan skenario fragmentasi klaster (*non-contiguous clusters*) atau korupsi pada area *payload* piksel.

---

## 7. Kesimpulan

Eksperimen sistematis terhadap 270 berkas citra korup membuktikan bahwa baik perangkat berbasis *signature* (`file`, `fidentify`, `PhotoRec`) maupun *image parser* (`Pillow`) memiliki tingkat sensitivitas yang sama pada offset awal berkas, dengan **First-Failure Threshold** dan **Majority-Failure Threshold** berada pada **L01 (1 byte)** untuk format JPEG, PNG, dan BMP. Pemulihan byte header berbasis *ground truth* terbukti efektif mengembalikan **100%** keterdeteksian, keterbukaan citra, dan integritas SHA-256 identik hingga tingkat kerusakan **L32 (32 byte)** dengan reproduksibilitas penuh (`100%`).
