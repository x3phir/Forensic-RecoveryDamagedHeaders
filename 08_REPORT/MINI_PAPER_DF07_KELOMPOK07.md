# Ground-Truth Evaluation of Signature-Based Detection, Image Parsing, and Header Repair on Damaged-Header Digital Images

**Harri Supriadi¹, Mohammad Mudrik Mujayyin², Nadhif Arva Anargya³**  
*Computer Science, Indonesia University of Education, Indonesia*

---

## Abstract

Kerusakan pada bagian awal berkas (*damaged header*) sering menyebabkan bukti citra digital gagal dikenali oleh perangkat forensik maupun gagal dibuka oleh *image viewer*, meskipun data piksel di dalamnya masih utuh. Penelitian ini mengukur ambang batas kegagalan (*failure threshold*) tiga perangkat deteksi dan *carving* berbasis *signature* (`file 5.45`, `fidentify 7.2`, dan `PhotoRec 7.2`) serta satu *image parser* (`Pillow 12.2.0`), sekaligus mengevaluasi efektivitas prosedur *transparent header repair* berbasis *ground truth* (`repair_headers.py 1.0`). Eksperimen terkendali dilaksanakan pada **45 citra sumber sintetik** berukuran $64 \times 64$ piksel (15 JPEG, 15 PNG, 15 BMP) yang dirusak secara deterministik dengan penimpaan byte nol (`0x00`) mulai offset `0` pada enam tingkat kerusakan (`L01`: 1 byte hingga `L32`: 32 byte), menghasilkan **270 berkas uji korup** dan enam kontainer disk mentah (`.dd`). Setiap konfigurasi dijalankan sebanyak tiga kali replikasi independen (`R1`–`R3`), menghasilkan **4.050 observasi** pada dataset final.

Sebelum perbaikan, seluruh perangkat deteksi, *carver*, dan *parser* mengalami kegagalan total (**0/270 terdeteksi dan 0/270 terbuka**) sejak kerusakan terendah `L01` (1 byte), dengan kesepakatan antar-perangkat **270/270 (100%)**; baik *first-failure* maupun *majority-failure threshold* berada pada `L01` untuk ketiga format. Setelah *header repair* menggunakan $N$ byte referensi *ground truth*, `file 5.45`, `fidentify 7.2`, dan `Pillow 12.2.0` mencapai pemulihan fungsional **270/270 (100%)** dan *exact repair* **270/270 (100% SHA-256 identik)**. Validasi silang `PhotoRec 7.2` pada enam kontainer hasil perbaikan berhasil mengekstrak `BMP_01.bmp` pada offset `0` (6/6 kontainer, 100% SHA-256 identik), namun gagal meng-carve berkas ke-2 hingga ke-45 akibat ketidaksejajaran sektor 512 byte pada konstruksi kontainer. Seluruh replikasi `R1`–`R3` bersifat deterministik (**100% *reproducibility rate***). Temuan ini terbatas pada citra sintetik, pola *zero-overwrite* pada offset 0, ketersediaan header *ground truth*, serta versi perangkat yang diuji.

**Kata kunci:** *damaged header, digital forensics, file signature, image parser, header repair, file carving, ground truth*

---

## 1. Introduction

### 1.1 Background

Berkas citra digital seperti JPEG, PNG, dan BMP merupakan salah satu jenis artefak paling sering dijumpai dalam investigasi forensik digital. Identifikasi dan interpretasi berkas-berkas tersebut tidak dilakukan dengan membaca bit mentah secara manual, melainkan melalui utilitas identifikasi berbasis tanda tangan biner (*magic bytes* / *file signature*), perangkat *file carving*, serta pustaka *image parser* (Carrier, 2005; Casey, 2011).

Setiap format citra menempatkan penanda identitas dan metadata struktural penting pada beberapa byte paling awal (*file header*). JPEG diawali penanda *Start of Image* (SOI) `FF D8` diikuti segmen aplikasi `APP0` (`FF E0`) dan pengenal `JFIF\0`; PNG diawali delapan byte *signature* tetap `89 50 4E 47 0D 0A 1A 0A` diikuti *chunk* kritis `IHDR` pada offset 8–32; sedangkan BMP diawali dua byte ASCII `BM` (`42 4D`) dalam *bitmap file header* 14 byte diikuti *DIB header* `BITMAPINFOHEADER` mulai offset 14. Karena perangkat pemeriksa bergantung pada struktur awal ini, kerusakan kecil pada header dapat memutus seluruh proses pengenalan dan pendekodean citra.

### 1.2 Problem Statements

Dalam skenario nyata, bagian header berkas dapat rusak akibat *bad sector*, kegagalan penulisan media penyimpanan, fragmentasi, maupun upaya *anti-forensics* berupa penghapusan selektif pada awal berkas. Pada kondisi tersebut, sebuah berkas citra sering kali diklasifikasikan sebagai data mentah (`data` atau `application/octet-stream`) dan ditolak oleh *image parser*, meskipun sebagian besar *payload* pikselnya masih utuh (Garfinkel, 2007).

Namun, belum banyak evaluasi terkendali yang mengukur secara persis pada tingkat kerusakan berapa (dari 1 byte hingga 32 byte) perangkat berbasis *signature* (`file`, `fidentify`, `PhotoRec`) dan *image parser* (`Pillow`) mulai gagal secara bersamaan atau berbeda, serta sejauh mana perbaikan header yang transparan dan berbasis *ground truth* mampu mengembalikan baik keterbukaan fungsional (*functional recovery*) maupun integritas kriptografis identik per byte (*exact repair*). Tanpa eksperimen berbasis *ground truth* yang terpisah dari keluaran *tool*, kesimpulan mengenai ketahanan perangkat forensik berisiko tidak terukur (NIST, 2024; Courrejou & Garfinkel, 2011).

### 1.3 Forensic Context

Kegagalan identifikasi dan pemulihan berkas dengan header rusak memiliki implikasi operasional langsung bagi investigator forensik digital (ISO/IEC, 2012; Maras, 2014):

- **Hilangnya bukti potensial (*false negative*):** Berkas citra yang hanya kehilangan 1 byte pertama akan terlewat oleh pemindaian otomatis berbasis *signature* maupun *file carving* konvensional.
- **Perbedaan pemulihan fungsional vs. integritas forensik:** Sebuah citra yang dapat dibuka kembali secara visual (*functional recovery*) belum tentu memiliki nilai *hash* SHA-256 yang identik dengan berkas aslinya (*exact repair*). Dalam proses pembuktian, kedua status tersebut harus dibedakan secara tegas dan dicatat dalam *chain of custody*.
- **Transparansi prosedur perbaikan:** Setiap tindakan rekonstruksi header harus dilakukan pada salinan kerja (*working copy*) tanpa menyentuh berkas asli (*baseline*), terdokumentasi secara deterministik, dan dapat direplikasi oleh pemeriksa independen.

### 1.4 Research Gap

Literatur terdahulu telah banyak membahas algoritma *file carving* dan validasi objek cepat pada berkas utuh maupun terfragmentasi (Richard & Roussev, 2005; Garfinkel, 2007; Garfinkel et al., 2010), serta evaluasi komparatif perangkat *carving* terhadap *ground truth* (Courrejou & Garfinkel, 2011). Akan tetapi, evaluasi sistematis berbasis *ground truth* yang menggabungkan tiga format citra (JPEG, PNG, BMP) di enam tingkat kerusakan header terkendali ($1, 2, 4, 8, 16, 32$ byte pada offset 0), membandingkan perangkat *signature*, *carver*, dan *parser* secara berpasangan (*paired comparison*), sekaligus menguji reproduksibilitas penuh dalam tiga replikasi independen masih jarang didokumentasikan secara terbuka dalam satu paket reproduksibel.

### 1.5 Research Questions

Penelitian ini dirancang untuk menjawab tiga *research question* (RQ) yang dibekukan dalam kontrak riset (*research contract*) sebelum eksperimen utama dijalankan:

- **RQ1:** Pada tingkat kerusakan header berapa berkas JPEG, PNG, dan BMP mulai gagal diidentifikasi oleh perangkat berbasis *signature* atau gagal dibuka oleh *image parser*?
- **RQ2:** Apakah perangkat berbasis *signature* (`file`, `fidentify`, `PhotoRec`) dan *image parser* (`Pillow`) memiliki ambang batas kegagalan yang berbeda untuk masukan korup yang sama?
- **RQ3:** Seberapa efektif perbaikan header sederhana (*transparent header repair*)—dengan memulihkan byte asli dari referensi *ground truth*—dalam mengembalikan identifikasi berkas, keterbukaan citra (*openability*), dan integritas identik per byte (*exact SHA-256 match*)?

### 1.6 Contribution

Kontribusi utama penelitian ini meliputi:

1. **Dataset *ground truth* dan korpus korupsi terkendali:** 45 citra sumber sintetik deterministik (15 JPEG, 15 PNG, 15 BMP) beserta 270 salinan kerja terkorupsi (`L01`–`L32`) dan enam kontainer `.dd`, lengkap dengan manifes SHA-256 dan *chain of custody*.
2. **Evaluasi komparatif lintas perangkat (4.050 observasi):** Pengujian berpasangan terhadap `file 5.45`, `fidentify 7.2`, `PhotoRec 7.2`, `Pillow 12.2.0`, dan `repair_headers.py 1.0` pada tiga replikasi independen (`R1`–`R3`).
3. **Pengukuran ambang batas dan analisis kegagalan:** Penetapan *first-failure* dan *majority-failure threshold*, pencatatan transparan *failed runs* (`WinError 740`), serta identifikasi fenomena ketidaksejajaran sektor 512 byte pada validasi silang *carving* PhotoRec.
4. **Paket reproduksibilitas penuh:** Seluruh skrip pembangkitan, korupsi, deteksi, perbaikan, replikasi, analisis statistik, visualisasi, serta log eksekusi mentah tersedia dan dapat diregenerasi ulang.

---

## 2. Related Work

### 2.1 File Header, Signature, dan Struktur Format Citra

Carrier (2005) menjelaskan pemisahan mendasar antara metadata sistem berkas dan konten data mentah; ketika metadata sistem berkas hilang atau rusak, penentuan tipe berkas sepenuhnya bergantung pada struktur internal data, terutama *file signature* pada awal berkas. Pada ranah grafis, setiap format citra mendefinisikan urutan byte awal yang ketat: JPEG mengandalkan penanda SOI `FF D8` dan segmen `APP0/JFIF`, PNG mensyaratkan 8-byte *signature* `89 50 4E 47 0D 0A 1A 0A` sebelum *chunk* `IHDR`, dan BMP mensyaratkan 2-byte *magic* `BM` (`42 4D`) pada *bitmap file header*. Pustaka pendekode citra seperti Pillow memanfaatkan pengenal header tersebut dalam `PIL.Image.open()` untuk memilih *decoder plugin* yang sesuai sebelum memvalidasi dan membaca piksel (Python Software Foundation, 2024).

### 2.2 Deteksi Tipe Berkas dan File Carving Forensik

Utilitas berbasis tanda tangan seperti `file` (libmagic) dan `fidentify` (bagian dari paket TestDisk/PhotoRec) mencocokkan pola byte pada offset awal berkas terhadap basis data *signature* internal (Carrier, 2021; Grenier, 2020). Pada level media penyimpanan mentah, perangkat *file carving* seperti Scalpel (Richard & Roussev, 2005) dan PhotoRec (Grenier, 2020) memindai sektor-sektor disk untuk menemukan pasangan *header/footer* tanpa bergantung pada tabel alokasi sistem berkas.

Garfinkel (2007) menunjukkan bahwa *carving* tradisional menghadapi tingkat *false positive* dan kegagalan tinggi bila tidak disertai validasi struktur objek per format, serta sangat rentan terhadap kerusakan pada blok awal berkas. Untuk skenario kerusakan lebih halus, Garfinkel et al. (2010) memperkenalkan pendekatan *block hashes* dan analisis sub-berkas guna mendeteksi fragmen data pada granularitas blok kecil.

### 2.3 Validasi Tool Forensik dan Ground Truth

Program *Computer Forensics Tool Testing* (CFTT) dari NIST (2024) menetapkan bahwa pengujian perangkat forensik harus memiliki spesifikasi uji, *ground truth* yang diketahui sebelumnya, kriteria evaluasi yang jelas, dan pelaporan yang transparan. Courrejou & Garfinkel (2011) menerapkan prinsip ini dalam studi komparatif perangkat *carving* (Foremost, Scalpel, PhotoRec, dan Adroit) menggunakan korpus uji ber-ground-truth guna mengukur akurasi pemulihan secara objektif. Prinsip penanganan bukti digital dan preservasi integritas melalui *cryptographic hashing* serta *chain of custody* juga diatur dalam ISO/IEC 27037:2012 (ISO/IEC, 2012), Casey (2011), dan Maras (2014).

### 2.4 Desain Eksperimen dan Reproducibility

Palmer (2001) dalam peta jalan riset DFRWS menekankan perlunya metodologi ilmiah yang terukur, dapat diulang, dan tervalidasi dalam penelitian forensik digital. Menindaklanjuti prinsip tersebut, penelitian ini menerapkan pembekuan kontrak riset (*pre-registration*), penguncian *baseline* bersifat *read-only* dengan hash SHA-256, pemisahan ketat antara *working copy* dan bukti asli, pencatatan *failed runs* tanpa penghapusan, serta replikasi tiga kali (`R1`–`R3`) untuk memverifikasi konsistensi hasil dan distribusi waktu eksekusi.

---

## 3. Method

### 3.1 Research Design

Penelitian ini menggunakan desain *controlled experimental study*. Variabel independen terdiri atas format citra (JPEG, PNG, BMP), tingkat kerusakan header ($N \in \{1, 2, 4, 8, 16, 32\}$ byte pada offset 0), serta perangkat uji (`file 5.45`, `fidentify 7.2`, `PhotoRec 7.2`, `Pillow 12.2.0`, dan `repair_headers.py 1.0`). Variabel dependen mencakup status deteksi *signature*, status *carving*, keterbukaan parser (`opens_before` dan `opens_after`), kecocokan hash SHA-256 pasca-perbaikan (`hash_after_repair_match`), tingkat kesepakatan antar-perangkat, *reproducibility rate*, dan waktu eksekusi (*runtime*).

### 3.2 Experimental Environment

Eksperimen dilaksanakan pada sistem operasi Microsoft Windows 11 (x86_64). Tabel 1 merangkum versi perangkat lunak yang digunakan pada eksperimen utama, replikasi, dan analisis.

*Tabel 1: Lingkungan Eksperimen dan Versi Perangkat Lunak*

| Komponen | Versi / Detail | Peran dalam Eksperimen |
| :--- | :--- | :--- |
| Sistem Operasi | Microsoft Windows 11 (AMD64 / x86_64) | Lingkungan eksekusi native Windows |
| Python | 3.11.9 (M1–M4, M7–M8) & 3.13.0 (M5–M6) | Runtime skrip pembangkitan, validasi, & analisis |
| `file` (CLI libmagic) | 5.45 (utama M5–M6); `python-magic-bin 0.4.14` / `file 5.46` (M1–M4) | Deteksi tipe berkas berbasis *magic bytes* |
| TestDisk / PhotoRec | 7.2 (`photorec_win.exe`, `fidentify_win.exe`) | *File carving* pada `.dd` & deteksi *signature* |
| Pillow | 12.2.0 (utama M5–M6); 11.3.0 (M1–M4, M7–M8) | *Image parser* (`open()`, `verify()`, `load()`) |
| `repair_headers.py` | 1.0 (skrip internal deterministik) | Restorasi $N$ byte header dari *ground truth* |
| pandas & matplotlib | pandas 3.0.3; matplotlib 3.11.0 | Analisis statistik & regenerasi grafik |

*Catatan transparansi lingkungan:* Tahap pembangkitan *baseline* dan deteksi awal (Minggu 1–4) dijalankan pada mesin operator pertama (Python 3.11.9, Pillow 11.3.0, `python-magic-bin 0.4.14` / `file 5.46`). Tahap *header repair*, validasi lintas perangkat, dan seluruh replikasi `R1`–`R3` yang membentuk dataset final `master_results.csv` (Minggu 5–6) dijalankan secara seragam pada satu sesi terkunci menggunakan Python 3.13.0, `file 5.45`, `Pillow 12.2.0`, `fidentify 7.2`, dan `PhotoRec 7.2` (tercatat pada `02_GROUND_TRUTH/chain_of_custody.csv` dan `08_REPORT/SUBMISSION_MINGGU_05.md` ISS-M5-01).

### 3.3 Dataset

Sebanyak **45 berkas citra sumber bersih** dibangkitkan secara sintetik menggunakan skrip deterministik `00_README/generate_sources.py` dengan *seed* berbasis SHA-256 (menggantikan fungsi `hash()` bawaan Python yang non-deterministik antar-sesi sejak pembaruan Minggu 6). Seluruh citra berdimensi $64 \times 64$ piksel RGB dan disimpan pada `01_SOURCE/` (Tabel 2).

*Tabel 2: Ringkasan Dataset Sumber Sintetik (`01_SOURCE/`)*

| Format | Jumlah Berkas | Dimensi | Rentang Ukuran Berkas | Struktur Header Awal (Offset 0–31) |
| :--- | :---: | :---: | :---: | :--- |
| **JPEG** | 15 (`JPEG_01.jpg`–`JPEG_15.jpg`) | $64 \times 64$ px | 1.085 – 1.972 byte | `FF D8` (SOI) + `FF E0` (APP0 `JFIF\0`) + DQT |
| **PNG** | 15 (`PNG_01.png`–`PNG_15.png`) | $64 \times 64$ px | 189 – 384 byte | `89 50 4E 47 0D 0A 1A 0A` (8B) + *chunk* `IHDR` |
| **BMP** | 15 (`BMP_01.bmp`–`BMP_15.bmp`) | $64 \times 64$ px | 12.342 byte (seragam) | `42 4D` (`BM`) + 14B File Header + DIB Header |
| **Total** | **45 berkas** | $64 \times 64$ px | 189 – 12.342 byte | 45/45 terverifikasi valid & *read-only* |

### 3.4 Ground Truth & Corruption Design

Sebelum modifikasi apa pun dilakukan, *hash* SHA-256 dan 64 byte pertama setiap berkas sumber direkam ke `02_GROUND_TRUTH/source_manifest.csv`, lalu seluruh berkas di `01_SOURCE/` dikunci sebagai *read-only* (`attrib +R`). Korupsi dilakukan hanya pada salinan kerja di `03_WORKING_COPY/` menggunakan `00_README/make_corruption.py` dengan model deterministik:

$$\text{Corrupted Data} = (\texttt{0x00} \times N) \mathbin{\Vert} \text{Original Data}[N:]$$

dengan offset awal `0` dan enam tingkat kerusakan: `L01` (1 byte), `L02` (2 byte), `L04` (4 byte), `L08` (8 byte), `L16` (16 byte), dan `L32` (32 byte). Kombinasi $45 \times 6$ menghasilkan **270 berkas uji korup** yang dicatat pada `02_GROUND_TRUTH/corruption_manifest.csv` beserta byte asli yang tertimpa dan hash SHA-256 sebelum/sesudah korupsi. Untuk pengujian *carving* `PhotoRec 7.2`, berkas-berkas pada masing-masing level digabungkan ke dalam enam kontainer disk mentah `04_TOOL_OUTPUT/containers/L01.dd` hingga `L32.dd` (masing-masing 395.105 byte, dipisahkan 4.096 byte nol sesuai panduan modul) menggunakan `00_README/build_level_containers.py`.

### 3.5 Evidence Integrity and Chain of Custody

Integritas *baseline* diverifikasi berulang kali sebelum dan sesudah tahap korupsi, perbaikan, serta replikasi melalui skrip otomatis (`validate_sources.py`, `validate_corruption.py`, dan `validate_repair.py`). Seluruh tahapan siklus hidup bukti—mulai pembuatan *baseline* (2026-10-07), penguncian *read-only*, injeksi korupsi, pengujian deteksi, *header repair*, percobaan gagal *carving* akibat UAC, replikasi `R1`–`R3`, hingga audit final—dicatat secara kronologis (append-only) pada `02_GROUND_TRUTH/chain_of_custody.csv` lengkap dengan *timestamp*, operator, lokasi, dan *hash* SHA-256 artefak keluaran.

### 3.6 Experimental Matrix

Setiap perangkat dijalankan secara independen sebanyak tiga kali replikasi (`R1`, `R2`, `R3`) pada 270 kasus uji, membentuk matriks eksperimen dengan total **4.050 baris observasi** unik pada `05_RAW_RESULTS/master_results.csv` (Tabel 3).

*Tabel 3: Matriks Eksperimen Utama dan Replikasi (`R1`–`R3`)*

| Format | Berkas Sumber | Level Korupsi | Kasus per Run | Perangkat Uji | Replikasi | Total Observasi |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| JPEG | 15 | 6 (`L01`–`L32`) | 90 | 5 | 3 (`R1`–`R3`) | 1.350 |
| PNG | 15 | 6 (`L01`–`L32`) | 90 | 5 | 3 (`R1`–`R3`) | 1.350 |
| BMP | 15 | 6 (`L01`–`L32`) | 90 | 5 | 3 (`R1`–`R3`) | 1.350 |
| **Total** | **45** | **6 level** | **270** | **5** | **3** | **4.050** |

### 3.7 Detection, Carving, and Header Repair Execution

Alur eksekusi dibagi menjadi empat komponen terpisah:

1. **Deteksi *signature*:** CLI `file 5.45` (`--mime-type` dan deskripsi) serta `fidentify 7.2 --check` dijalankan per berkas pada kondisi pra-perbaikan dan pasca-perbaikan.
2. ***Image parsing*:** `Pillow 12.2.0` menguji keterbukaan citra melalui `Image.open()`, `verify()`, dan pemuatan piksel `load()`; setiap *exception* dicatat utuh pada log CSV.
3. ***File carving*:** `PhotoRec 7.2` (`photorec_win.exe`) dijalankan pada enam kontainer korup `L01.dd`–`L32.dd` sebanyak 3 replikasi (`18` run) dengan hak akses Administrator (`run_week6_photorec_rep.py`), serta divalidasi silang pada enam kontainer hasil perbaikan (`L01_repaired.dd`–`L32_repaired.dd`).
4. ***Transparent header repair*:** `repair_headers.py 1.0` membaca tepat $N$ byte pertama dari berkas *ground truth* yang bersesuaian pada `01_SOURCE/` lalu menuliskannya ke offset `0..N-1` pada salinan baru di `04_TOOL_OUTPUT/repaired/` (dan `replicated/R1..R3/`), kemudian menghitung *hash* SHA-256 hasil perbaikan.

### 3.8 Success Criteria and Threshold Rules

Seluruh aturan keberhasilan dan ambang batas dibekukan pada `00_README/research_contract.md` sebelum eksperimen utama dijalankan:

- **Detection Success:** Perangkat (`file` / `fidentify`) melaporkan format atau MIME yang sesuai dengan *ground truth* (`image/jpeg`, `image/png`, `image/bmp` atau `image/x-ms-bmp`). Klasifikasi `data`, `application/octet-stream`, `unknown`, atau format keliru dihitung gagal (`FN`).
- **Openability Success:** `Pillow` membuka, memverifikasi, dan memuat berkas tanpa *exception* dengan atribut `.format` yang cocok dengan *ground truth*.
- **Carving Recovery Success:** `PhotoRec` menghasilkan berkas pada direktori keluaran **dan** berkas tersebut tervalidasi formatnya serta dapat dibuka oleh `Pillow`.
- **Functional Repair vs. Exact Repair:** *Functional repair* terpenuhi bila berkas hasil perbaikan terdeteksi benar oleh `file` dan dapat dibuka oleh `Pillow`; *exact repair* terpenuhi hanya bila $\text{SHA-256}(\text{repaired}) = \text{SHA-256}(\text{source})$.
- **First-Failure Threshold:** Tingkat kerusakan terkecil di mana minimal 1 berkas gagal pada suatu kombinasi format $\times$ perangkat.
- **Majority-Failure Threshold:** Tingkat kerusakan terkecil di mana lebih dari 50% berkas (>7 dari 15 berkas) gagal pada suatu kombinasi format $\times$ perangkat.

### 3.9 Metrics

Metrik evaluasi yang dihitung secara otomatis oleh `00_README/generate_week7_analysis.py` dirangkum pada Tabel 4.

*Tabel 4: Definisi Metrik Evaluasi*

| Metrik | Formula / Definisi |
| :--- | :--- |
| Precision | $\text{TP} / (\text{TP} + \text{FP})$ (bernilai `0,0` jika $\text{TP} = 0$) |
| Recall | $\text{TP} / (\text{TP} + \text{FN})$ |
| F1-score | $2 \times (\text{Precision} \times \text{Recall}) / (\text{Precision} + \text{Recall})$ |
| Paired Agreement Rate | Jumlah kasus dengan status identik pada kedua perangkat / 270 |
| Reproducibility Rate | Jumlah kasus dengan status identik di `R1`, `R2`, dan `R3` / 270 |
| Runtime Distribution | Median, *Interquartile Range* (IQR), Min, dan Maks dalam detik/milidetik |

### 3.10 Reproducibility Design

Reproduksibilitas dijaga melalui: (1) pembangkitan *baseline* dengan *seed* SHA-256 deterministik dan *overwrite guard*, (2) penguncian *baseline* *read-only*, (3) pemisahan direktori keluaran per replikasi (`R1`, `R2`, `R3`), (4) penyimpanan keluaran mentah asli (`05_RAW_RESULTS/`), (5) *version pinning* di `00_README/requirements.txt`, serta (6) skrip regenerasi tunggal untuk tabel analisis dan grafik (`00_README/generate_week7_analysis.py`).

---

## 4. Results

### 4.1 Baseline & Corruption Validation Outcome

Validasi *baseline* (`validate_sources.py`) mengonfirmasi bahwa **45/45 berkas sumber** di `01_SOURCE/` utuh, terdeteksi benar oleh `file` dan `Pillow`, serta 100% cocok dengan hash SHA-256 pada `source_manifest.csv`. Validasi korupsi (`validate_corruption.py`) mengonfirmasi bahwa **270/270 berkas korup** di `03_WORKING_COPY/` memiliki nilai `0x00` tepat pada offset `0..N-1`, identik per byte dengan *baseline* pada offset `N..EOF`, dan cocok 100% dengan `corruption_manifest.csv`, sementara *baseline* tetap tidak berubah.

### 4.2 Pre-Repair Detection, Carving, and Openability (RQ1 & RQ2)

Sebelum perbaikan header, seluruh **270 berkas korup** gagal diidentifikasi oleh perangkat *signature* (`file 5.45`, `fidentify 7.2`), gagal di-*carve* oleh `PhotoRec 7.2`, dan gagal dibuka oleh `Pillow 12.2.0` (Tabel 5). Seluruh keluaran `file 5.45` melaporkan `application/octet-stream` (`data`), `fidentify 7.2` melaporkan `unknown`, `Pillow 12.2.0` membangkitkan `PIL.UnidentifiedImageError`, dan `PhotoRec 7.2` melaporkan `0` berkas terpulihkan (`896 sectors contain unknown data`).

*Tabel 5: Ringkasan Ambang Batas Kegagalan Pra-Repair per Format dan Perangkat (R1, n = 270)*

| Format | Perangkat Uji | First-Failure Threshold | Majority-Failure Threshold | Kegagalan L01–L32 (per Level) | Total Gagal |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **JPEG** | `file 5.45`, `fidentify 7.2`, `PhotoRec 7.2`, `Pillow 12.2.0` | **L01 (1 B)** | **L01 (1 B)** | 15/15 (100%) di semua level | 90/90 (100%) |
| **PNG** | `file 5.45`, `fidentify 7.2`, `PhotoRec 7.2`, `Pillow 12.2.0` | **L01 (1 B)** | **L01 (1 B)** | 15/15 (100%) di semua level | 90/90 (100%) |
| **BMP** | `file 5.45`, `fidentify 7.2`, `PhotoRec 7.2`, `Pillow 12.2.0` | **L01 (1 B)** | **L01 (1 B)** | 15/15 (100%) di semua level | 90/90 (100%) |

![Kurva Ambang Kegagalan Deteksi dan Pembukaan File (RQ1)](../06_ANALYSIS/figures/fig1_rq1_failure_threshold_curve.png)

**Gambar 1.** Kurva ambang kegagalan deteksi *signature* dan *openability* pada format JPEG, PNG, dan BMP dari kondisi bersih (0 B) hingga kerusakan `L32` (32 B). Penurunan 100% terjadi serentak pada `L01` (1 byte).

### 4.3 Post-Repair Recovery and Exact Hash Validation (RQ3)

Setelah *transparent header repair* dijalankan oleh `repair_headers.py 1.0`, seluruh **270/270 berkas** berhasil dipulihkan secara fungsional maupun identik per byte (Tabel 6). Metrik klasifikasi dan pemulihan meningkat dari `Precision = 0,0`, `Recall = 0,0`, `F1 = 0,0` (pra-perbaikan) menjadi `Precision = 1,0`, `Recall = 1,0`, `F1 = 1,0` (pasca-perbaikan) untuk `file 5.45`, `fidentify 7.2`, `Pillow 12.2.0`, dan verifikasi SHA-256.

*Tabel 6: Metrik Klasifikasi dan Pemulihan Sebelum vs. Sesudah Header Repair (n = 270 per Tahap)*

| Tahap | Perangkat / Metrik | TP | FP | TN | FN | Precision | Recall | F1-score |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Before Repair** | `file 5.45` | 0 | 0 | 0 | 270 | 0,000 | 0,000 | 0,000 |
| **Before Repair** | `fidentify 7.2` | 0 | 0 | 0 | 270 | 0,000 | 0,000 | 0,000 |
| **Before Repair** | `PhotoRec 7.2` (18 run `.dd`) | 0 | 0 | 0 | 270 | 0,000 | 0,000 | 0,000 |
| **Before Repair** | `Pillow 12.2.0` | 0 | 0 | 0 | 270 | 0,000 | 0,000 | 0,000 |
| **After Repair** | `file 5.45` | 270 | 0 | 0 | 0 | 1,000 | 1,000 | 1,000 |
| **After Repair** | `fidentify 7.2` | 270 | 0 | 0 | 0 | 1,000 | 1,000 | 1,000 |
| **After Repair** | `Pillow 12.2.0` (`open`, `verify`, `load`) | 270 | 0 | 0 | 0 | 1,000 | 1,000 | 1,000 |
| **After Repair** | *Exact Repair* (`SHA-256 Match`) | 270 | 0 | 0 | 0 | 1,000 | 1,000 | 1,000 |

![Perbandingan Performa Antar-Tool Sebelum vs. Sesudah Header Repair (RQ2 & RQ3)](../06_ANALYSIS/figures/fig2_rq2_rq3_before_vs_after_repair.png)

**Gambar 2.** Perbandingan tingkat keberhasilan antar-perangkat sebelum dan sesudah *header repair*. Untuk `PhotoRec 7.2`, validasi silang pada enam kontainer hasil perbaikan berhasil mengekstrak `BMP_01.bmp` pada offset 0 (6/6 kontainer; 6/270 berkas = 2,2%), sedangkan berkas ke-2 hingga ke-45 tidak ter-carve karena ketidaksejajaran sektor 512 byte (dijelaskan pada Bagian 4.5).

### 4.4 Paired Cross-Tool Comparison (RQ2)

Perbandingan berpasangan (*paired comparison*) terhadap 270 kasus yang sama menunjukkan tidak adanya satu pun ketidaksepakatan (*disagreement = 0*) antara perangkat berbasis *signature* dan *image parser* baik sebelum maupun sesudah perbaikan (Tabel 7).

*Tabel 7: Perbandingan Berpasangan Antar-Perangkat (n = 270 Kasus)*

| Pasangan Perangkat | Total Kasus | Keduanya Sukses | Keduanya Gagal | Disagreement | Agreement Rate |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `file 5.45` vs. `fidentify 7.2` (Before) | 270 | 0 | 270 | 0 | **1,000 (100%)** |
| `file 5.45` vs. `PhotoRec 7.2` (Before) | 270 | 0 | 270 | 0 | **1,000 (100%)** |
| `file 5.45` vs. `Pillow 12.2.0` (Before) | 270 | 0 | 270 | 0 | **1,000 (100%)** |
| `file 5.45` vs. `Pillow 12.2.0` (After Repair) | 270 | 270 | 0 | 0 | **1,000 (100%)** |

### 4.5 Error Analysis, Failed Runs, and Sector Alignment Finding

Seluruh kasus kegagalan dan anomali operasional yang ditemukan selama eksperimen dicatat secara transparan tanpa penghapusan:

1. **Kegagalan Pra-Repair (270/270 kasus):** Gambar 4 memperlihatkan matriks kegagalan yang seragam (0/15 di seluruh 18 sel format $\times$ level) sebelum perbaikan dan pemulihan seragam (15/15 di seluruh 18 sel) sesudah perbaikan.
2. **Failed Runs UAC pada PhotoRec (Minggu 5, ISS-M5-03):** Percobaan awal menjalankan `photorec_win.exe 7.2` dari sesi non-Administrator diblokir oleh Windows UAC (`[WinError 740] The requested operation requires elevation`) pada 6/6 kontainer. Catatan *failed runs* tersebut dipertahankan pada `week5_execution.log` dan `chain_of_custody.csv`. Setelah dieksekusi ulang pada sesi Administrator, seluruh 6/6 kontainer (Minggu 5) dan 18/18 kontainer replikasi `R1`–`R3` (Minggu 6) selesai dengan `returncode = 0` dan `0` berkas ter-carve.
3. **Temuan Validasi Silang PhotoRec & Ketidaksejajaran Sektor 512 Byte:** Pada enam kontainer hasil perbaikan (`L01_repaired.dd`–`L32_repaired.dd`), `PhotoRec 7.2` berhasil mengekstrak tepat 1 berkas per kontainer (`f0000000.bmp`, ukuran 12.342 byte, 6/6 terbuka oleh Pillow, dan **6/6 cocok SHA-256 dengan `01_SOURCE/BMP_01.bmp`**). Berkas ke-2 hingga ke-45 tidak ter-carve karena konstruksi kontainer modul menggunakan pemisah tetap 4.096 byte nol setelah berkas berukuran 12.342 byte ($12.342 + 4.096 = 16.438$ byte; $16.438 \bmod 512 = 54$), sehingga header berkas berikutnya tidak jatuh pada batas sektor 512 byte yang dipindai oleh PhotoRec.

![Matriks Error Analysis dan Pemulihan per Format dan Level Korupsi](../06_ANALYSIS/figures/fig4_error_analysis_matrix.png)

**Gambar 4.** Matriks *error analysis* sebelum perbaikan (kiri: 0/15 di seluruh sel format $\times$ level) dibandingkan sesudah *header repair* (kanan: 15/15 pulih dan cocok SHA-256 di seluruh sel).

### 4.6 Reproducibility and Runtime Efficiency

Seluruh 5 perangkat mencapai ***reproducibility rate* 100% (270/270 kasus identik di `R1`, `R2`, dan `R3`)** pada 4.050 observasi (Tabel 8 dan Gambar 3).

*Tabel 8: Ringkasan Reproduksibilitas dan Distribusi Waktu Eksekusi (`R1`–`R3`, n = 810 Baris per Perangkat)*

| Perangkat & Versi | Kasus / Rep | Total Baris | Identik (`R1=R2=R3`) | Reproducibility | Median (ms) | IQR (ms) | Rentang Min–Maks (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Pillow 12.2.0` | 270 | 810 | 270/270 | **1,000** | 0,584 | 0,120 | 0,449 – 126,009 |
| `repair_headers.py 1.0` | 270 | 810 | 270/270 | **1,000** | 0,755 | 0,233 | 0,593 – 33,758 |
| `fidentify 7.2` | 270 | 810 | 270/270 | **1,000** | 60,796 | 8,300 | 50,280 – 119,754 |
| `file 5.45` | 270 | 810 | 270/270 | **1,000** | 68,968 | 8,180 | 61,515 – 164,247 |
| `PhotoRec 7.2` (`.dd`) | 270 | 810 | 270/270 | **1,000** | 2.070,274 | 11,778 | 2.057,474 – 2.085,524 |

![Efisiensi dan Sebaran Runtime per Tool (R1–R3)](../06_ANALYSIS/figures/fig3_runtime_efficiency_per_tool.png)

**Gambar 3.** Perbandingan median dan rentang min–maks *runtime* (skala logaritmik) pada lima perangkat uji di seluruh tiga replikasi (`R1`–`R3`, $n = 810$ per perangkat).

---

## 5. Discussion

### 5.1 Ambang Batas Kegagalan Identifikasi dan Pembukaan Berkas (RQ1)

**Jawaban RQ1:** Pada korpus citra sintetik yang diuji dengan pola penimpaan `0x00` dimulai dari offset `0`, berkas JPEG, PNG, dan BMP mulai gagal diidentifikasi maupun dibuka tepat pada tingkat kerusakan **L01 (1 byte)**. Tidak ditemukan toleransi parsial pada salah satu format pun; *first-failure threshold* dan *majority-failure threshold* sama-sama jatuh di `L01`.

Secara struktural, hasil ini konsisten dengan spesifikasi format biner masing-masing citra. Pada JPEG, mengganti byte offset `0` (`0xFF` menjadi `0x00`) menghancurkan penanda wajib *Start of Image* (`FF D8`), meskipun byte `D8 FF E0` dan string `JFIF` masih utuh di offset `1–9` pada `L01`. Pada PNG, byte `0x89` di offset `0` adalah bagian tak terpisahkan dari *8-byte signature* untuk mendeteksi korupsi transmisi 7-bit; hilangnya 1 byte pertama langsung menggugurkan pemeriksaan header sebelum *chunk* `IHDR` sempat dibaca. Pada BMP, hilangnya byte `'B'` (`0x42`) merusak tanda tangan `'BM'` sehingga baik *magic database* maupun parser menolak memproses *DIB header* di belakangnya.

### 5.2 Perbandingan Sensitivitas Signature Tools vs. Image Parser (RQ2)

**Jawaban RQ2:** Pada pola kerusakan *zero-overwrite* di offset `0`, perangkat berbasis *signature* (`file 5.45`, `fidentify 7.2`, `PhotoRec 7.2`) dan *image parser* (`Pillow 12.2.0`) **tidak memiliki perbedaan ambang batas kegagalan** (*paired agreement* = 100%, 0 *disagreement*). Keempatnya runtuh secara serentak pada `L01`.

Temuan ini menunjukkan bahwa `Pillow` pun bergantung pada pengenalan *magic bytes* awal untuk memilih *decoder plugin* (Python Software Foundation, 2024) sebelum melangkah ke parsing struktural segmen atau piksel. Perbedaan antara alat berbasis *signature* dan *parser* kemungkinan baru muncul apabila kerusakan terjadi **setelah** *magic bytes* awal (misalnya offset $\ge 2$ pada JPEG/BMP atau offset $\ge 8$ pada PNG), di mana *signature detector* berpotensi tetap mengenali tipe berkas sementara *parser* gagal mendekode metadata `IHDR`/DQT/DIB. Hipotesis tersebut berada di luar pola offset `0` eksperimen ini dan menjadi arah lanjutan yang penting.

### 5.3 Efektivitas Transparent Header Repair dan Fenomena Alignment Carving (RQ3)

**Jawaban RQ3:** Ketika $N$ byte header asli tersedia sebagai *ground truth* dan kerusakan terbatas pada 1–32 byte pertama, prosedur *transparent header repair* (`repair_headers.py 1.0`) mencapai efektivitas **100% pemulihan fungsional** dan **100% *exact repair*** (`270/270` cocok SHA-256) di seluruh tingkat `L01`–`L32` dengan median *runtime* hanya `0,755 ms` per berkas.

Selain itu, pengujian validasi silang `PhotoRec 7.2` mengungkap dua wawasan teknis penting:
1. Keberhasilan PhotoRec mengekstrak `BMP_01.bmp` pada offset `0` di 6/6 kontainer hasil perbaikan (dengan SHA-256 identik) berbanding terbalik dengan kegagalan 0/18 run pada kontainer korup. Ini membuktikan bahwa kegagalan *carving* pada offset `0` memang disebabkan oleh rusaknya *magic bytes*, bukan kegagalan proses eksekusi.
2. Kegagalan PhotoRec mengekstrak berkas ke-2 hingga ke-45 pada kontainer hasil perbaikan menunjukkan ketergantungan kuat *file carver* konvensional terhadap *512-byte sector alignment* (Garfinkel, 2007). Di dunia nyata, penyisipan pemisah non-selaras sektor dalam pembuatan kontainer uji dapat menghasilkan *false negative* yang berasal dari konstruksi *test image*, bukan dari kerusakan berkas itu sendiri.

### 5.4 Forensic Implications

Berdasarkan bukti terukur pada penelitian ini, terdapat empat implikasi praktis bagi investigasi forensik digital:

1. **Kerentanan ekstrem terhadap kerusakan 1 byte di offset 0:** Satu byte nol di awal berkas cukup membuat seluruh *tool* deteksi, *carving*, dan *parser* standar melabeli citra sebagai `data` tak dikenal. Investigator tidak boleh mengasumsikan bahwa hasil `0 carved files` dari *carver* berarti tidak ada artefak citra pada media.
2. **Pemisahan wajib antara *functional recovery* dan *exact repair*:** Pencatatan *hash* SHA-256 sebelum dan sesudah perbaikan wajib dipertahankan agar status integritas barang bukti tetap teraudit sesuai ISO/IEC 27037:2012.
3. **Efisiensi *pipeline* in-process vs. CLI eksternal:** Pustaka *in-process* Python (`Pillow` `0,584 ms`, `repair_headers.py` `0,755 ms`) sekitar 80–118 kali lebih cepat dibandingkan pemanggilan proses CLI per berkas (`fidentify` `60,796 ms`, `file` `68,968 ms`), dan ribuan kali lebih cepat dibanding pemindaian kontainer `.dd` (`PhotoRec` `2,070 s`).
4. **Verifikasi *alignment* pada pengujian *carving*:** Pembuatan *disk image* uji untuk evaluasi *file carving* harus memastikan setiap berkas dimulai pada kelipatan batas sektor (512 byte atau 4.096 byte) agar efek kerusakan header tidak tercampur dengan artefak *misalignment*.

---

## 6. Threats to Validity

### 6.1 Internal Validity

- **Pergantian lingkungan Python antara Minggu 4 dan Minggu 5–6:** Tahap awal menggunakan Python 3.11.9 (`Pillow 11.3.0`, `python-magic-bin 0.4.14`), sedangkan tahap perbaikan dan replikasi penuh menggunakan Python 3.13.0 (`Pillow 12.2.0`, `file 5.45`). *Mitigasi:* Seluruh 4.050 observasi pada `master_results.csv` dan hasil komparasi akhir dibangkitkan ulang secara seragam dalam satu lingkungan terkunci pada Minggu 5–6.
- **Koreksi visualisasi audit Minggu 8:** Pada audit Minggu 8 ditemukan ketidakakuratan representasi batang pasca-repair `PhotoRec 7.2` pada draf awal Gambar 2 Minggu 7 serta tumpang-tindih legenda pada Gambar 2 dan Gambar 3. *Mitigasi:* Dibuat skrip deterministik `00_README/generate_week7_analysis.py` untuk meregenerasi seluruh CSV analisis dan grafik langsung dari `master_results.csv` dan `photorec_repaired_check.csv`.

### 6.2 External Validity

- **Citra sintetik berukuran kecil:** Seluruh 45 citra sumber berukuran $64 \times 64$ piksel yang dibangkitkan secara sintetik, jauh lebih kecil dan seragam dibanding foto kamera nyata (yang umumnya memiliki metadata EXIF/ICC panjang dan ukuran beberapa megabita).
- **Satu sistem operasi:** Seluruh eksperimen dijalankan pada Windows 11 x86_64; *runtime* absolut dapat berbeda pada Linux/macOS atau perangkat keras penyimpanan berbeda.

### 6.3 Construct Validity

- **Konstruksi kontainer `.dd` non-selaras sektor:** Pemisah 4.096 byte nol pada berkas berukuran 12.342 byte menyebabkan berkas ke-2 hingga ke-45 tidak sejajar dengan batas sektor 512 byte, sehingga angka pemulihan pasca-repair PhotoRec (6/270 berkas) tidak mencerminkan kegagalan header melainkan batasan *alignment* kontainer. Hal ini dilaporkan secara eksplisit pada Bagian 4.5 dan Gambar 2.
- **Ketersediaan *ground truth* pada *repair*:** Keberhasilan 100% *exact repair* mengukur batas atas (*upper bound*) rekonstruksi saat header asli diketahui, bukan performa *blind header reconstruction*.

### 6.4 Reproducibility Threats

Angka *runtime* mencakup *overhead* pembuatan proses (*process spawning*) pada utilitas CLI (`file`, `fidentify`, `PhotoRec`) dan dipengaruhi kondisi I/O disk pada saat eksekusi. Penggunaan median dan IQR pada 810 observasi per perangkat meredam pengaruh *outlier* sesaat (seperti lonjakan awal cache I/O hingga `126 ms` pada `Pillow`).

---

## 7. Limitations

### 7.1 Dataset Limitation

Penelitian ini hanya menguji 45 berkas citra sintetik ($64 \times 64$ piksel) untuk tiga format raster umum (JPEG, PNG, BMP). Format citra modern lain seperti WebP, HEIC, TIFF, atau RAW kamera serta berkas ber-EXIF kompleks tidak termasuk dalam cakupan.

### 7.2 Corruption Model Limitation

Pola kerusakan dibatasi pada *zero-overwrite* (`0x00`) secara kontigu mulai dari offset `0` hingga maksimal `32` byte. Pola kerusakan pada offset internal (offset $> 0$ dengan *magic bytes* tetap utuh), korupsi byte acak, pemotongan ukuran berkas (*truncation*), fragmentasi klaster, maupun kerusakan *payload* piksel tidak diuji.

### 7.3 Ground-Truth Repair Limitation

`repair_headers.py 1.0` mensyaratkan keberadaan berkas sumber asli atau salinan $N$ byte header *ground truth*. Pada investigasi nyata tanpa referensi asli, perbaikan kerusakan `L16`–`L32` (yang telah menimpa *chunk* `IHDR` PNG, tabel DQT JPEG, atau *DIB header* BMP) tidak dapat dilakukan hanya dengan menempelkan *magic bytes* generik, melainkan memerlukan rekonstruksi parameter dimensi, *color type*, atau tabel kuantisasi secara heuristik.

### 7.4 Container Alignment & Generalization Limitation

Temuan penelitian ini tidak dapat digeneralisasikan begitu saja ke:
- Versi lain dari `file`, `Pillow`, `fidentify`, atau `PhotoRec`.
- Perangkat *carving* atau *forensic suite* lain seperti Scalpel, Foremost, Autopsy/TSK, atau *deep-learning header repair*.
- Skenario kontainer disk nyata dengan sistem berkas NTFS/EXT4 atau fragmen berkas yang terpisah antar-klaster.

---

## Conclusion

Penelitian ini menjawab ketiga *research question* melalui eksperimen terkendali terhadap 45 citra sumber sintetik, 270 berkas korup (`L01`–`L32`), lima komponen perangkat lunak, dan 4.050 observasi lintas tiga replikasi independen (`R1`–`R3`):

- **RQ1:** Pada pola kerusakan *zero-overwrite* di offset `0`, berkas JPEG, PNG, dan BMP gagal diidentifikasi dan gagal dibuka secara serentak sejak tingkat kerusakan terendah **L01 (1 byte)**. Baik *first-failure threshold* maupun *majority-failure threshold* berada pada `L01` untuk ketiga format.
- **RQ2:** Perangkat berbasis *signature* (`file 5.45`, `fidentify 7.2`, `PhotoRec 7.2`) dan *image parser* (`Pillow 12.2.0`) menunjukkan ambang batas kegagalan yang **identik** (*paired agreement* 270/270 = 100%, 0 *disagreement*), karena seluruhnya bergantung pada *magic bytes* di offset `0`.
- **RQ3:** Prosedur *transparent header repair* berbasis *ground truth* (`repair_headers.py 1.0`) berhasil memulihkan **270/270 berkas (100%)** secara fungsional (`file`, `fidentify`, `Pillow`) sekaligus mencapai **100% *exact repair*** (`SHA-256` identik) di seluruh tingkat kerusakan hingga `L32`, dengan *reproducibility rate* **100%** di `R1`–`R3`. Validasi silang `PhotoRec 7.2` mengonfirmasi bahwa berkas yang sejajar sektor di offset `0` (`BMP_01.bmp`) kembali dapat di-*carve* (6/6 kontainer, 100% SHA-256 identik) setelah header diperbaiki.

**Kesimpulan forensik:** Kerusakan sekecil 1 byte pada offset awal cukup melumpuhkan seluruh rantai deteksi dan *carving* forensik standar secara total dan deterministik. Sebaliknya, ketika *payload* tetap utuh dan referensi header tersedia, pemulihan yang transparan dan terverifikasi SHA-256 dapat mengembalikan integritas bukti secara sempurna. Kesimpulan ini terbatas pada korpus citra sintetik, pola *zero-overwrite* offset 0, serta versi perangkat yang diuji.

---

## Reproducibility Package

Seluruh eksperimen dapat direplikasi menggunakan artefak pada repositori `DF07_Kelompok07` (`Forensic-RecoveryDamagedHeaders`):

*Tabel 9: Struktur Komponen Reproduksibilitas*

| Tahap Pemrosesan | Komponen Skrip / Direktori |
| :--- | :--- |
| 1. Baseline & Hash Acuan | `01_SOURCE/`, `02_GROUND_TRUTH/source_manifest.csv`, `00_README/generate_sources.py`, `validate_sources.py` |
| 2. Injeksi & Validasi Korupsi | `03_WORKING_COPY/L01..L32/`, `02_GROUND_TRUTH/corruption_manifest.csv`, `00_README/make_corruption.py`, `validate_corruption.py` |
| 3. Deteksi Awal & Header Repair | `00_README/detect_file_magic.py`, `check_pillow.py`, `repair_headers.py`, `validate_repair.py` |
| 4. Kontainer `.dd` & Carving | `00_README/build_level_containers.py`, `run_photorec_and_fidentify.py`, `04_TOOL_OUTPUT/containers/` |
| 5. Replikasi 3x (`R1`–`R3`) & Finalisasi | `00_README/run_week6_replication.py`, `run_week6_photorec_rep.py`, `finalize_week6_data.py`, `05_RAW_RESULTS/master_results.csv` |
| 6. Analisis Statistik & Visualisasi | `00_README/generate_week7_analysis.py`, `06_ANALYSIS/week7_*.csv`, `06_ANALYSIS/figures/fig1..fig4.png` |
| 7. Chain of Custody & Audit | `02_GROUND_TRUTH/chain_of_custody.csv`, `08_REPORT/REPRODUCIBILITY_AUDIT_WEEK_08.md` |

**Perintah minimal untuk mereplikasi satu eksperimen representatif dan meregenerasi seluruh analisis:**

*Tabel 10: Urutan Perintah Minimal Replikasi*

| Instruksi Eksekusi (Jalankan di Root Repositori) | Deskripsi Operasional |
| :--- | :--- |
| `pip install -r 00_README/requirements.txt` | Pemasangan pustaka Python dependen (`Pillow`, `pandas`, `matplotlib`) |
| `python 00_README/validate_sources.py` | Verifikasi integritas 45 berkas *baseline* (`01_SOURCE/`) terhadap SHA-256 |
| `python 00_README/validate_corruption.py` | Verifikasi 270 berkas korup (`03_WORKING_COPY/`) terhadap `corruption_manifest.csv` |
| `python 00_README/repair_headers.py` | Menjalankan *transparent header repair* pada 270 berkas ke `04_TOOL_OUTPUT/repaired/` |
| `python 00_README/validate_repair.py` | Validasi ulang `file 5.45`, `Pillow`, dan kecocokan SHA-256 (270/270) |
| `python 00_README/generate_week7_analysis.py` | Regenerasi 4 tabel CSV analisis dan 4 grafik (`06_ANALYSIS/figures/`) dari `master_results.csv` |

**Expected output:** `validate_sources.py` keluar dengan `EXIT 0` (45/45 valid); `validate_corruption.py` 270/270 PASS; `repair_headers.py` dan `validate_repair.py` menghasilkan `270/270` *exact SHA-256 match* serta `270/270` terdeteksi dan terbuka; `generate_week7_analysis.py` menghasilkan 4 berkas `week7_*.csv` dan 4 gambar resolusi 300 DPI pada `06_ANALYSIS/figures/`. Untuk menjalankan ulang replikasi `PhotoRec 7.2` (`run_week6_photorec_rep.py`), gunakan terminal Windows dengan hak akses Administrator serta parameter `--testdisk-dir`.

**Requirements:** Python 3.10+, Pillow ($\ge$11.0.0; utama 12.2.0), pandas ($\ge$2.0.0), matplotlib ($\ge$3.8.0), CLI `file` (5.45), dan TestDisk/PhotoRec 7.2 (rincian lengkap pada `00_README/requirements.txt` dan `00_README/environment.txt`).

---

## References

Carrier, B. (2005). *File system forensic analysis*. Addison-Wesley Professional.

Carrier, B. (2021). *The Sleuth Kit user documentation*. https://www.sleuthkit.org/sleuthkit/

Casey, E. (2011). *Digital evidence and computer crime: Forensic science, computers, and the internet* (3rd ed.). Academic Press.

Courrejou, T., & Garfinkel, S. L. (2011). *A comparative analysis of file carving software* (Technical Report NPS-CS-11-006). Naval Postgraduate School.

Garfinkel, S. L. (2007). Carving contiguous and fragmented files with fast object validation. *Digital Investigation*, 4(Suppl.), S2–S12. https://doi.org/10.1016/j.diin.2007.06.017

Garfinkel, S. L., Nelson, A., White, D., & Roussev, V. (2010). Using purpose-built functions and block hashes to enable small block and sub-file forensics. *Digital Investigation*, 7(Suppl.), S13–S23. https://doi.org/10.1016/j.diin.2010.05.003

Grenier, C. (2020). *PhotoRec: File data recovery software documentation and source code* (Version 7.2) [Computer software]. CGSecurity. https://www.cgsecurity.org/wiki/PhotoRec

International Organization for Standardization. (2012). *Information technology — Security techniques — Guidelines for identification, collection, acquisition and preservation of digital evidence* (ISO/IEC Standard No. 27037:2012). https://www.iso.org/standard/44381.html

Maras, M. H. (2014). *Computer forensics: Cybercriminals, laws, and evidence* (2nd ed.). Jones & Bartlett Learning.

National Institute of Standards and Technology. (2024). *Computer Forensics Tool Testing (CFTT) program*. https://www.nist.gov/itl/csd/software-quality-group/computer-forensics-tool-testing-program-cftt

Palmer, G. (2001). *A road map for digital forensic research* (Technical Report DTR-T001-01). Digital Forensic Research Workshop (DFRWS).

Python Software Foundation. (2024). *Pillow (PIL Fork) documentation* (Version 12.2.0) [Computer software]. https://pillow.readthedocs.io/

Richard, G. G., III, & Roussev, V. (2005). Scalpel: A frugal, high performance file carver. *Proceedings of the 2005 Digital Forensics Research Workshop (DFRWS)*, New Orleans, LA, USA.
