# Literature Matrix — DF07 Mini Proposal

Tanggal: 2026-10-08 (disinkronkan ke `mini_proposal_draft.md`)
Jumlah referensi: 13 (target modul Minggu 1: 10–15)
Sumber kanonik: Daftar Pustaka `mini_proposal_draft.md` (13 entri, serba tersitasi di body).
File pendukung: seluruh 13 entri memiliki arsip di folder `referensi/` (lihat `referensi/STATUS_REFERENSI.md`).

| ID | Reference | Type | Relevance | Used In | File di `referensi/` |
|---|---|---|---|---|---|
| R01 | Carrier, B. (2005). File System Forensic Analysis. Addison-Wesley. | Book | Prinsip analisis file system, konsep metadata vs konten, dasar pemahaman lokasi data file | &sect;1.1; &sect;2.1; &sect;2.2; &sect;2.6 | `Carrier_2005_File_System_Forensic_Analysis_OfficialPage.html` |
| R02 | Carrier, B. (2021). The Sleuth Kit User Documentation. | Official docs | Fungsi tools TSK (file/stat/tsk_recover) dalam deteksi & evaluasi | &sect;3.5; &sect;3.6 | `Sleuth_Kit_Documentation.html` |
| R03 | Casey, E. (2011). Digital Evidence and Computer Crime (3rd ed.). Academic Press. | Book | Landasan penanganan bukti digital dan batasan scope riset | &sect;1.1; &sect;1.5; &sect;2.1; &sect;3.10 | `Casey_2011_Digital_Evidence_Computer_Crime_OfficialPage.html` |
| R04 | Courrejou, T., & Garfinkel, S. L. (2011). A Comparative Analysis of File Carving Software. NPS-CS-11-006. | Technical report | Metodologi pembandingan carver (Foremost, Scalpel, PhotoRec, Adroit) terhadap ground truth | &sect;2.4; &sect;2.7; &sect;3.5; &sect;3.6 | `Courrejou_Garfinkel_2011_Comparative_Carving_NPS.pdf` |
| R05 | Garfinkel, S. L. (2007). Carving contiguous and fragmented files with fast object validation. Digital Investigation 4(S), S2&ndash;S12. | Journal (DFRWS) | Validasi header/footer sebagai tahap awal carving; validator per format | &sect;2.4; &sect;2.6; &sect;2.7 | `Garfinkel_2007_Fast_Object_Validation.pdf` |
| R06 | Garfinkel, S. L., Nelson, A., White, D., & Roussev, V. (2010). Purpose-built functions and block hashes for small block and sub-file forensics. Digital Investigation 7, S13&ndash;S23. | Journal (DFRWS) | Recovery granular halus (hash per blok), dasar validasi/repair byte-level | &sect;2.4; &sect;2.6; &sect;2.7 | `Garfinkel_et_al_2010_Block_Hashes_Sub-file_Forensics.pdf` |
| R07 | Grenier, C. (2020). PhotoRec Documentation and Source Code. | Official tool docs | Perilaku PhotoRec sebagai file carver (pilot P8; carve signature-based) | &sect;2.4; &sect;3.5 | `PhotoRec_Documentation.html` |
| R08 | ISO/IEC. (2012). Guidelines for identification, collection, acquisition and preservation of digital evidence (ISO/IEC 27037:2012). | Official standard | Acuan penanganan & preservasi bukti digital, relevan dengan chain of custody eksperimen | &sect;1.1; &sect;2.1; &sect;3.10 | `ISO_IEC_27037_2012_OfficialPage.html` |
| R09 | Maras, M. H. (2014). Computer Forensics: Cybercriminals, Laws, and Evidence. Jones & Bartlett. | Book | Konteks investigasi forensik dan kehati-hatian hukum saat mengenali/memperbaiki file | &sect;2.1; &sect;3.10 | `Maras_2014_Computer_Forensics_OfficialPage.html` |
| R10 | NIST. (2024). Computer Forensics Tool Testing Program (CFTT). | Official program | Kerangka validasi tool: spesifikasi, test plan, kriteria, laporan | &sect;2.1; &sect;3.5; &sect;3.7; &sect;3.8 | `NIST_CFTT.html` |
| R11 | Palmer, G. (2001). A Road Map for Digital Forensic Research (DTR-T001-01). DFRWS. | Technical report | Kerangka riset forensik digital & konsep recovery/serbuan penelitian | &sect;2.1; &sect;2.7 | `Palmer_2001_Road_Map_DFRWS.pdf` |
| R12 | Python Software Foundation. (2024). Pillow (PIL Fork) Documentation. | Official tool docs | `PIL.Image.open()` mengenali format dari isi file; dasar kriteria openability (RQ1) | &sect;3.5; &sect;3.6; &sect;3.7 | `Pillow_Documentation.html` |
| R13 | Richard, G. G., III, & Roussev, V. (2005). Scalpel: A frugal, high performance file carver. DFRWS 2005. | Conference paper | File carver berbasis database header/footer; pemulihan tanpa metadata | &sect;2.4; &sect;2.6; &sect;2.7; &sect;3.5 | `Richard_Roussev_2005_Scalpel.pdf` |

## Distribusi kategori (pengelompokan isi, selaras dengan RQ)

| Kategori | Referensi |
|---|---|
| A. Prinsip forensik digital & kerangka penelitian/bukti/hukum | R03, R08, R09, R11 |
| B. File system / file header & signature | R01, R02 |
| C. File carving / recovery | R04, R05, R06, R13 |
| D. Validasi tool forensik | R04, R10 |
| E. Parser & openability (basis evaluasi) | R07, R12 |
| F. Damaged/corrupted file recovery | R04, R05, R06 |

## Catatan verifikasi

- Setiap entri di atas tersitasi di tubuh `mini_proposal_draft.md` dan memiliki arsip file di `referensi/`
  (PDF full-text atau halaman katalog/manual/dokumentasi resmi untuk entri berbayar).
- Tidak ada referensi yang dikutip tanpa verifikasi; tidak ada angka hasil eksperimen yang dirujuk dari
  literatur sebagai hasil penelitian ini.
- Referensi yang sebelumnya tidak valid (Clark & Dickson 2010, Penrose et al. 2013) telah dihapus dari
  daftar ini dan dari draft; penggantinya terverifikasi pada 2026-10-08.
- Modul (tugas &sect;13) memuat daftar sumber tool/dataset yang direkomendasikan (CFTT, CFReDS, TSK,
  PhotoRec, dll.) sebagai acuan teknis; daftar pustaka formal proposal menggunakan 13 entri di atas.