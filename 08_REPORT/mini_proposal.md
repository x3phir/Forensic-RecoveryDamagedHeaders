MINI PROPOSAL
DETEKSI DAN RECOVERY FILE DENGAN DAMAGED HEADER







Disusun Oleh Kelompok 7:
Harri Supriadi 2405547
Mohammad Mudrik Mujayyin 2407142
Nadhif Arva Anargya 2404336





PROGRAM STUDI ILMU KOMPUTER
FAKULTAS PENDIDIKAN MATEMATIKA DAN ILMU PENGETAHUAN ALAM
UNIVERSITAS PENDIDIKAN INDONESIA
2026
BAB I
PENDAHULUAN
1.1 Latar Belakang
File digital memainkan peranan yang sangat krusial sebagai barang bukti utama dalam penanganan insiden kejahatan siber maupun pembuktian perkara hukum (Palmer, 2001). Dalam ranah forensik digital, integritas dan keabsahan identifikasi file menjadi landasan dasar agar bukti digital dapat diterima di pengadilan (Casey, 2011). Identifikasi file secara konvensional maupun sistemik sangat bergantung pada struktur internal berkas, khususnya pada bagian awal berkas yang dikenal sebagai file header dan file signature atau magic bytes (Carrier, 2005).
Dalam praktik investigasi forensik di lapangan, investigator sering kali menemukan berkas digital yang mengalami kerusakan header (damaged header). Kerusakan ini dapat disebabkan oleh korupsi media penyimpanan, kerusakan sektor disk (bad sector), proses transmisi jaringan yang tidak sempurna, hingga tindakan penyuntingan destruktif yang sengaja dilakukan oleh pelaku kejahatan untuk menyembunyikan bukti (Garfinkel, 2007). Kerusakan pada struktur header dapat menyebabkan sistem operasi, utilitas sistem, maupun parser aplikasi gagal mengenali tipe berkas atau gagal menampilkan konten berkas tersebut.
Kondisi tersebut menuntut investigator forensik digital untuk memiliki metode yang terukur dan objektif dalam mengidentifikasi serta memulihkan berkas terkorupsi. Keberhasilan alat forensik digital (forensic tools) dalam mengenali dan memulihkan berkas sangat bergantung pada sejauh mana kerusakan header terjadi. Oleh karena itu, diperlukan sebuah pengujian eksperimental terkontrol berbasis ground truth untuk mengukur batas ketahanan (threshold) alat deteksi forensik dan parser gambar.
Penelitian ini memfokuskan pengujian pada tiga format gambar yang berorientasi pada penggunaan luas di masyarakat dan investigasi, yaitu JPEG, PNG, dan BMP. Melalui perancangan eksperimen terkontrol, penelitian ini diharapkan dapat mengisi celah penelitian (research gap) mengenai pengukuran tingkat kerusakan header secara kuantitatif serta menguji efektivitas rekonstruksi header sederhana pada berkas gambar yang data ground truth-nya diketahui.
1.2 Rumusan Masalah
Berdasarkan latar belakang yang telah diuraikan, rumusan masalah dalam penelitian ini dirumuskan ke dalam tiga pertanyaan penelitian (Research Questions):
RQ1. Pada tingkat kerusakan header berapa JPEG/PNG/BMP mulai gagal diidentifikasi atau dibuka?
RQ2. Apakah signature-based tool dan image parser memiliki threshold kegagalan yang berbeda?
RQ3. Seberapa efektif repair sederhana ketika ground truth header tersedia?
1.3 Tujuan Penelitian
Tujuan utama dari penelitian ini adalah untuk mengukur threshold kerusakan header dan keberhasilan repair pada file image yang ground truth-nya diketahui.
1.4 Manfaat Penelitian
Penelitian ini diharapkan memberikan dua manfaat utama:
Manfaat Akademis: Memberikan kontribusi berupa data empiris kuantitatif mengenai tingkat ketahanan file signature dan image parser terhadap kerusakan header pada format JPEG, PNG, dan BMP.
Manfaat Praktis: Memberikan panduan dan wawasan teknis bagi penyidik serta praktisi forensik digital mengenai batas efektivitas utilitas deteksi berbasis signature serta prosedur perbaikan (repair) header berbasis ground truth.
1.5 Batasan Penelitian
Untuk menjaga fokus dan kelayakan pelaksanaan eksperimen oleh mahasiswa, penelitian ini dibatasi pada aspek-aspek berikut:
Objek penelitian terbatas pada tiga format berkas gambar digital: JPEG, PNG, dan BMP.
Kerusakan header dibatasi pada byte awal file (start-of-file bytes) menggunakan pola penimpalan nol (zero-overwrite) secara deterministik.
Tingkat kerusakan header diuji pada enam variasi ukuran: 1 byte, 2 byte, 4 byte, 8 byte, 16 byte, dan 32 byte.
Pengujian menggunakan dataset sintetis yang dibuat secara terkontrol dengan data ground truth (header asli dan nilai hash awal) yang tersimpan sempurna.
Metode pemulihan (recovery) dibatasi pada teknik perbaikan (repair) header sederhana dengan mengganti byte yang terkorupsi menggunakan byte header asli dari ground truth.
Hasil penelitian ini hanya berlaku untuk pola kerusakan terkontrol yang diuji dan tidak digeneralisasi untuk seluruh bentuk kerusakan berkas digital di alam nyata.
BAB II
TINJAUAN PUSTAKA
2.1 Digital Forensics
Digital Forensics atau Forensik Digital merupakan cabang ilmu pengetahuan forensik yang berfokus pada identifikasi, akuisisi, pengawetan, analisis, dan penyajian bukti digital yang disimpan atau ditransmisikan dalam bentuk elektronik (Palmer, 2001). Menurut Maras (2014), prinsip utama dalam forensik digital adalah menjaga integritas data bukti agar tetap sesuai dengan kondisi aslinya saat ditemukan. Proses ini dijamin melalui pelaksanaan prosedur chain of custody yang ketat serta penerapan fungsi cryptographic hash untuk memastikan bukti tidak mengalami perubahan (unaltered) selama proses analisis berlangsung (Casey, 2011; ISO/IEC, 2012).
2.2 File Signature dan File Header
Setiap berkas digital memiliki struktur internal yang membedakannya dari jenis berkas lain. Salah satu elemen terpenting dalam struktur berkas adalah file header, yang terletak pada bagian awal aliran byte (byte stream) berkas (Carrier, 2005). Di dalam file header terdapat kumpulan byte khusus yang dikenal sebagai file signature atau magic bytes. File signature merupakan urutan byte tetap yang digunakan oleh sistem operasi, utilitas deteksi, dan aplikasi untuk mengidentifikasi tipe atau format berkas secara langsung tanpa bergantung pada ekstensi nama berkas (Carrier, 2005).
2.3 Damaged Header pada File Digital
Kerusakan pada header (damaged header) terjadi ketika urutan byte pada area start-of-file mengalami korupsi, kehilangan data, atau tertimpa oleh nilai byte lain. Menurut Garfinkel (2007), kerusakan header dapat dipicu oleh kegagalan perangkat keras pada media penyimpanan, gangguan sinyal saat pengiriman data, penyuntingan yang terputus, atau upaya destruktif yang disengaja. Kerusakan pada magic bytes atau struktur meta header menyebabkan parser gagal mengenali batasan data, sehingga aplikasi menandai berkas sebagai berkas rusak (corrupted file) atau unknown format.
2.4 File Carving dan Signature-Based Detection
File carving adalah teknik ekstraksi dan pemulihan berkas dari media penyimpanan berdasarkan karakteristik struktur internal berkas tanpa memanfaatkan informasi dari metadata file system (Garfinkel, 2007; Richard & Roussev, 2005). Metode signature-based detection bekerja dengan memindai byte stream untuk mencocokkan pola magic bytes awal (header signature) dan pola akhir berkas (footer signature) (Richard & Roussev, 2005). Jika header signature mengalami kerusakan, alat file carving berbasis pola baku dapat gagal mendeteksi keberadaan berkas tersebut (Richard & Roussev, 2005; Courrejou & Garfinkel, 2011).
2.5 Image File Format: JPEG, PNG, dan BMP
Tiga format gambar utama yang diuji dalam penelitian ini memiliki karakteristik struktur header yang berbeda:
JPEG (Joint Photographic Experts Group): Menggunakan struktur penanda (marker). Berkas JPEG diawali dengan marker Start of Image (SOI) berupa nilai hexadecimal FF D8, diikuti oleh marker aplikasi seperti APP0 (FF E0) atau APP1 (FF E1) yang memuat identifikasi EXIF atau JFIF.
PNG (Portable Network Graphics): Memiliki signature header tetap sepanjang 8 byte, yaitu 89 50 4E 47 0D 0A 1A 0A dalam representasi hexadecimal. Setelah signature, berkas PNG disusun atas struktur chunk, diawali dengan chunk IHDR yang memuat informasi dimensi dan kedalaman warna.
BMP (Bitmap): Berkas BMP diawali dengan struktur BITMAPFILEHEADER sepanjang 14 byte. Dua byte pertama merupakan magic bytes 42 4D (karakter ASCII 'BM'), yang diikuti oleh informasi ukuran berkas dan offset data piksel (BITMAPINFOHEADER).
2.6 File Recovery dan Header Repair
File recovery merupakan tindakan memulihkan aksesibilitas atau struktur berkas agar dapat dibaca kembali oleh sistem. Ketika kerusakan berkas terbatas pada struktur header awal sedangkan data konten (seperti data kompresi piksel) masih utuh, teknik header repair berbasis penulisan ulang byte (byte overwrite) menggunakan data header original dapat memulihkan fungsionalitas berkas tersebut secara utuh.
2.7 Penelitian Terdahulu
Penelitian mengenai ketahanan file carving dan rekonstruksi berkas telah dilakukan oleh beberapa peneliti. Garfinkel (2007) mengembangkan rapid object validation untuk carving serta mencatat bahwa validasi terhadap header menjadi langkah awal penentuan kandidat berkas yang valid. Richard dan Roussev (2005) merancang Scalpel, carver berbasis header/footer berkinerja tinggi yang kemudian banyak dijadikan pembanding. Courrejou dan Garfinkel (2011) membandingkan empat carver (Foremost, Scalpel, PhotoRec, dan Adroit) dan menemukan bahwa tidak ada satu carver pun yang mampu memulihkan seluruh berkas uji, dengan PhotoRec secara umum tampil terbaik. Pendekatan carving berbasis hash blok yang memanfaatkan ground truth juga ditunjukkan oleh Garfinkel et al. (2010) untuk forensik sub-file. Selain itu, National Institute of Standards and Technology (NIST, 2024) melalui program Computer Forensics Tool Testing (CFTT) secara berkala menekankan pentingnya pengujian validasi alat forensik terhadap berbagai kondisi korupsi berkas untuk memastikan keandalan hasil investigasi di pengadilan. Penelitian ini melanjutkan fokus pengujian tersebut dengan menyajikan batas kerusakan byte (byte-level failure threshold) secara eksplisit untuk format JPEG, PNG, dan BMP.
BAB III
METODOLOGI PENELITIAN
3.1 Jenis dan Pendekatan Penelitian
Penelitian ini menggunakan pendekatan kuantitatif berbasis eksperimen laboratorium terkontrol. Eksperimen dirancang untuk menguji respons alat forensik dan image parser terhadap variasi tingkat kerusakan header yang diinjeksikan secara deterministik pada sampel gambar.
3.2 Research Questions
Penelitian ini memelihara dan menjawab tiga pertanyaan penelitian utama dari modul:
RQ1. Pada tingkat kerusakan header berapa JPEG/PNG/BMP mulai gagal diidentifikasi atau dibuka?
RQ2. Apakah signature-based tool dan image parser memiliki threshold kegagalan yang berbeda?
RQ3. Seberapa efektif repair sederhana ketika ground truth header tersedia?
3.3 Dataset dan Ground Truth
Dataset penelitian disusun mengikuti ketentuan eksplisit dari modul:
Jumlah Sampel Asli: Minimal 45 source images sintetis, yang terdiri dari:
15 sampel berkas JPEG
15 sampel berkas PNG
15 sampel berkas BMP
Ground Truth: Untuk setiap source image, nilai hash SHA-256 awal dan susunan byte header original dicatat dan disimpan sebagai data ground truth.
Manajemen Berkas: Seluruh proses pengrusakan (corruption) hanya dilakukan pada salinan kerja (working synthetic copies). Berkas master original (baseline) disimpan terpisah dan tidak boleh diubah setelah nilai hash awal dicatat.
3.4 Skenario Kerusakan Header
Proses corruption dilakukan secara deterministik pada bagian awal berkas (offset 0x00) dengan mengganti (zero-overwrite) byte asli menggunakan nilai byte 0x00. Variasi tingkat kerusakan (corruption levels) yang diuji adalah:
1 byte
2 byte
4 byte
8 byte
16 byte
32 byte
3.5 Tools yang Digunakan
Perangkat lunak dan utilitas yang direncanakan dalam penelitian ini meliputi:
Python Byte Editor / Script: Skrip kustom Python untuk melakukan zero-overwrite deterministik, ekstraksi byte, dan proses repair header berbasis ground truth.
PhotoRec: Utilitas file carving berbasis signature (Grenier, 2020).
The Sleuth Kit: Framework analisis forensik digital untuk menguji identifikasi dan ekstraksi berkas (Carrier, 2021).
Pillow (PIL) / ImageMagick: Library parser dan rendering gambar berbasis Python untuk menguji fungsionalitas pembukaan berkas (Python Software Foundation, 2024).
Hex Viewer / CLI (xxd): Utilitas baris perintah untuk inspeksi visual struktur byte berkas.
SHA-256 Utility: Utilitas kriptografi untuk perhitungan dan validasi nilai hash integritas berkas.
3.6 Rancangan Eksperimen
Eksperimen dirancang menggunakan matriks kombinasi antara tipe berkas dan tingkat kerusakan (corruption level).
Tabel 3.1 Experimental Matrix

Tipe File
Corruption Level (Byte)
Minimum Source Images
Total Corrupted Files
JPEG
1, 2, 4, 8, 16, 32
15
90
PNG
1, 2, 4, 8, 16, 32
15
90
BMP
1, 2, 4, 8, 16, 32
15
90
Total
-
45
270

Rancangan eksperimen pada Tabel 3.1 menghasilkan perhitungan: 45 source images x 6 corruption levels = 270 corrupted files. Angka 270 ini merupakan jumlah berkas terkorupsi hasil turunan, bukan jumlah source images independen.
3.7 Metrik Evaluasi
Penelitian ini menggunakan metrik kuantitatif berikut:
Persentase berkas terkorupsi yang berhasil diidentifikasi tipe formatnya secara benar oleh utilitas deteksi (file command atau PhotoRec).
Persentase berkas terkorupsi yang berhasil direkonstruksi dan dapat dibuka kembali secara valid oleh image parser (Pillow).
Persentase kesesuaian nilai hash SHA-256 antara berkas hasil repair dengan berkas baseline original.
Persentase konsistensi hasil pengujian ketika prosedur eksperimen diulang.
Waktu eksekusi yang dibutuhkan oleh tiap alat dalam melakukan proses deteksi dan perbaikan (dalam milidetik atau detik).
Untuk menentukan batas kegagalan, digunakan dua definisi threshold secara terpisah untuk setiap alat deteksi:
Level byte kerusakan terkecil ketika setidaknya satu berkas pada tipe format tersebut mulai mengalami kegagalan deteksi atau gagal dibuka.
Level byte kerusakan terkecil ketika lebih dari 50% berkas pada tipe format tersebut mengalami kegagalan deteksi atau gagal dibuka.
Threshold dari alat deteksi berbasis signature dan image parser dianalisis secara terpisah dan tidak digabungkan menjadi satu nilai tunggal karena mekanisme kerjanya yang berbeda.
3.8 Prosedur Penelitian
Alur pelaksanaan penelitian dirancang secara berurutan sebagai berikut:
Membuat 45 source images sintetis (15 JPEG, 15 PNG, 15 BMP).
Mencatat nilai hash SHA-256 dan menyimpan struktur header original sebagai data ground truth.
Membuat salinan kerja (working copies) dari seluruh source images.
Melakukan corruption secara deterministik pada byte awal file (offset 0x00) sesuai experimental matrix (1, 2, 4, 8, 16, 32 byte).
Menguji identifikasi format berkas terkorupsi menggunakan utilitas file command.
Menguji kemampuan membuka berkas terkorupsi menggunakan parser Pillow.
Menguji kemampuan signature-based detection dan file carving menggunakan PhotoRec.
Melakukan perbaikan (repair) pada berkas terkorupsi menggunakan data header original dari ground truth sumber yang sama.
Menguji kembali berkas hasil repair menggunakan parser Pillow.
Membandingkan nilai hash SHA-256 berkas hasil repair dengan nilai hash baseline original.
Menghitung detection rate dan repair success rate.
Menentukan first_failure_threshold dan majority_failure_threshold.
Melakukan replikasi eksperimen untuk memastikan stabilitas hasil.
Menganalisis hasil eksperimen dan menyusun pembahasan.
3.9 Replikasi dan Reproducibility
Untuk menjamin prinsip reproducibility dalam forensik digital, seluruh skrip pengrusakan dan pengujian dieksekusi secara terautomasi. Eksperimen pada konfigurasi utama diulang minimal 3 kali eksekusi (runs). Seluruh keluaran mentah (raw output) dan log kesalahan (failed runs) tidak dihapus, melainkan didokumentasikan secara lengkap untuk dianalisis.
3.10 Etika dan Keamanan Data
Dataset yang digunakan dalam penelitian ini sepenuhnya berupa gambar sintetis yang dibuat khusus untuk kepentingan riset akademis, sehingga tidak memuat data pribadi, data sensitif, atau hak cipta pihak ketiga. Prinsip chain of custody digital diterapkan dengan mengisolasi berkas master baseline dalam direktori terproteksi read-only serta mencatat seluruh riwayat perubahan dalam bentuk log eksekusi (ISO/IEC, 2012).
BAB IV
RENCANA HASIL DAN JADWAL PENELITIAN
4.1 Rencana Hasil Penelitian
Sebagai rancangan proposal Minggu 1, bab ini memuat rencana pengumpulan data hasil eksperimen yang akan dilaksanakan. Data yang akan dikumpulkan mencakup:
Log hasil identifikasi format dari file command untuk 270 berkas terkorupsi.
Log keberhasilan pembukaan berkas oleh library Pillow sebelum dan sesudah repair.
Rekapitulasi jumlah berkas yang berhasil diekstrak oleh PhotoRec.
Matriks pencocokan hash SHA-256 sebelum damage, setelah damage, dan setelah repair.
Catatan runtime eksekusi proses perbaikan dan pemindaian.
4.2 Rencana Analisis Data
Rencana analisis data dirancang untuk menjawab setiap Research Question:
Menganalisis tabel persentase keberhasilan pembukaan berkas oleh Pillow untuk menentukan nilai first_failure_threshold dan majority_failure_threshold pada masing-masing format JPEG, PNG, dan BMP.
Membandingkan kurva tingkat deteksi antara utilitas berbasis signature (file command dan PhotoRec) dengan image parser (Pillow) guna membuktikan perbedaan batas toleransi kegagalan antar alat.
Menganalisis repair success rate dan hash match rate setelah dilakukan injeksi header ground truth untuk mengukur efektivitas teknik repair sederhana.
Melakukan inspeksi mendalam menggunakan hex viewer pada berkas yang mengalami kondisi anomali (misalnya berkas yang masih dapat dibuka meskipun header awal tertimpa) untuk mengidentifikasi bagian struktur header yang masih dapat ditoleransi oleh parser.
4.3 Rencana Visualisasi
Untuk mempermudah pemahaman hasil analisis, direncanakan beberapa bentuk visualisasi data:
Grafik garis yang menayangkan penurunan tingkat deteksi seiring bertambahnya byte yang terkorupsi pada tiap alat.
Grafik batang yang membandingkan tingkat keberhasilan pemulihan berkas antar tingkat kerusakan.
Diagram komparatif ketahanan header antara JPEG, PNG, dan BMP.
Diagram lingkaran atau tabel komparasi integritas SHA-256 sebelum dan sesudah proses repair.
Grafik efisiensi waktu proses pemindaian dan rekonstruksi.
4.4 Jadwal Penelitian
Penelitian direncanakan berlangsung selama 8 minggu sesuai dengan alur modul mata kuliah Riset Forensik Digital.
Tabel 4.1 Jadwal Penelitian (8 Minggu)

No
Kegiatan
M1
M2
M3
M4
M5
M6
M7
M8
1
Perancangan Mini Proposal & Metodologi
X














2
Pembuatan Dataset Sintetis & Ground Truth


X












3
Pengembangan Skrip Corruption & Repair




X










4
Pelaksanaan Eksperimen Deteksi & Parsing






X








5
Pelaksanaan Pengujian PhotoRec








X






6
Pelaksanaan Replikasi & Pengumpulan Log










X




7
Analisis Data, Threshold, & Visualisasi












X


8
Penyusunan Laporan Akhir Riset














X

4.5 Luaran Penelitian
Luaran yang ditargetkan dari penelitian ini meliputi:
Laporan lengkap hasil riset forensik digital dalam bentuk dokumen akademis.
Skrip automasi Python untuk pengrusakan terkontrol, pengujian parser, dan rekonstruksi header.
Dataset sintetis 45 source images beserta 270 corrupted working files dan log pengujian lengkap yang siap direplikasi.
DAFTAR PUSTAKA
Carrier, B. (2005). File System Forensic Analysis. Addison-Wesley Professional.
Carrier, B. (2021). The Sleuth Kit User Documentation. Sleuth Kit Digital Forensics. https://www.sleuthkit.org/sleuthkit/man/
Casey, E. (2011). Digital Evidence and Computer Crime: Forensic Science, Computers and the Internet (3rd ed.). Academic Press.
Courrejou, T., & Garfinkel, S. L. (2011). A Comparative Analysis of File Carving Software (Technical Report NPS-CS-11-006). Naval Postgraduate School. https://hdl.handle.net/10945/15281
Garfinkel, S. L. (2007). Carving contiguous and fragmented files with fast object validation. Digital Investigation, 4 (Supplement), S2–S12. https://doi.org/10.1016/j.diin.2007.06.017
Garfinkel, S. L., Nelson, A., White, D., & Roussev, V. (2010). Using purpose-built functions and block hashes to enable small block and sub-file forensics. Digital Investigation, 7, S13–S23. https://doi.org/10.1016/j.diin.2010.05.003
Grenier, C. (2020). PhotoRec Documentation and Source Code. TestDisk & PhotoRec. https://www.cgsecurity.org/wiki/PhotoRec
ISO/IEC. (2012). Information technology — Security techniques — Guidelines for identification, collection, acquisition and preservation of digital evidence (ISO/IEC 27037:2012). International Organization for Standardization.
Maras, M. H. (2014). Computer Forensics: Cybercriminals, Laws, and Evidence. Jones & Bartlett Publishers.
NIST. (2024). Computer Forensics Tool Testing Program (CFTT). National Institute of Standards and Technology. https://www.nist.gov/itl/csd/secure-systems-and-applications/computer-forensics-tool-testing-program-cftt
Palmer, G. (2001). A Road Map for Digital Forensic Research (Technical Report DTR-T001-01). First Digital Forensic Research Workshop (DFRWS). https://dfrws.org/
Python Software Foundation. (2024). Pillow (PIL Fork) Documentation: Image Processing in Python. https://pillow.readthedocs.io/
Richard, G. G., III, & Roussev, V. (2005). Scalpel: A frugal, high performance file carver. Proceedings of the Digital Forensic Research Workshop (DFRWS 2005), New Orleans, LA.
