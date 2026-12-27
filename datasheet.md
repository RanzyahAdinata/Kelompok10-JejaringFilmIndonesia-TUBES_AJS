# Datasheet: Jejaring Kolaborasi Perfilman Indonesia 2016–2025

**Kelompok 10 — Analisis Jejaring Sosial, S1 Informatika Telkom University (2026/2027)**\
Syahdan Rizqi Ruhendy · Resan So · Ranzyah Adinata Aldo Ala Alfreda\
Versi: 27 Desember 2026 · Lisensi: CC BY-SA 4.0 · Format mengikuti *Datasheets for Datasets* (Gebru dkk., 2021)

| Ringkasan | |
|---|---|
| Jenis graf | satu mode (orang–orang), tidak berarah, berbobot, bertanggal |
| Simpul / sisi | **2.134** orang / **13.554** sisi (density 0,0060) |
| Film sumber | 1.102 film ber-infobox, rilis 2016–2025 |
| Berkas | `nodes.csv`, `edges.csv`, `metadata.json`, `notebook.ipynb`; jaringan per periode di `1_pengumpulan_data/hasil/periode/` (`nodes_<periode>.csv`, `edges_<periode>.csv`) |
| Sumber | Wikipedia bahasa Indonesia (MediaWiki API), Wikidata (hanya untuk filter usia) |

## 1. Motivasi

**Untuk apa dataset dibuat?** Untuk memetakan jejaring kolaborasi sutradara dan pemeran dalam industri film Indonesia 2016–2025, sehingga dapat dijawab: (1) bagaimana struktur dasar jaringan dan apakah bersifat small-world atau scale-free; (2) siapa figur sentral dan figur jembatan; (3) komunitas produksi apa yang terbentuk dan apakah lebih dibentuk oleh studio atau sutradara; (4) bagaimana struktur jaringan berubah sebelum (2016–2019), selama (2020–2021), dan sesudah (2022–2025) pandemi COVID-19.

**Mengapa jaringan ini belum tersedia?** Kajian jejaring industri film umumnya memakai basis data global (IMDb) dan berfokus pada industri film Amerika Serikat atau industri besar lain (Dadlani dkk., 2024). Repositori jaringan umum (SNAP, KONECT) tidak memuat korpus perfilman Indonesia. Dataset ini dibangun sendiri dari sumber terbuka berbahasa Indonesia dan didokumentasikan agar dapat dipakai ulang dan digabung ke korpus jejaring Indonesia mata kuliah.

**Siapa pembuat dan pendananya?** Kelompok 10 mata kuliah Analisis Jejaring Sosial (dosen: Assoc. Prof. Dr. Warih Maharani), tanpa pendanaan khusus.

## 2. Komposisi

**Simpul**: satu orang, yaitu sutradara atau salah satu dari **6 pemeran teratas** pada infobox film. Angka 6 adalah rata-rata jumlah pemeran yang tercantum pada infobox (6,22 pemeran per film dari 1.066 film), dibulatkan. Atribut:

| Kolom | Isi |
|---|---|
| `id` | `wiki:<judul_halaman>` bila punya halaman Wikipedia (73,5% simpul), selain itu `nama:<nama_ternormalisasi>` |
| `label` | nama yang paling sering tercantum (tanpa keterangan disambiguasi seperti "(pelawak)") |
| `peran` | `pemeran` (1.706), `sutradara` (375), `keduanya` (53) |
| `jumlah_film` | jumlah film unik 2016–2025 (median 1, maks. 35; 58,8% orang hanya tercatat di satu film; 126 orang ≥ 10 film) |
| `tahun_pertama` | tahun film pertama dalam rentang data (bukan tahun debut karier) |
| `studio_utama` | rumah produksi yang paling sering muncul di film-filmnya; kosong untuk 131 orang |

**Sisi**: dua orang pernah terlibat dalam film yang sama. `source < target` (urutan abjad), tanpa *self-loop* dan tanpa duplikat. Atribut: `weight` = jumlah film bersama (93,7% sisi berbobot 1; maks. 12, Adipati Dolken–Rako Prijanto), `timestamp` = tahun film bersama pertama, `tahun_terakhir` = tahun film bersama terakhir, `film_bersama` = judul film dipisah "; ".

**Subgraf per periode** (dibangun hanya dari film pada periode tersebut):

| Periode | Film | Simpul | Sisi |
|---|---|---|---|
| Sebelum pandemi (2016–2019) | 483 | 1.303 | 6.279 |
| Selama pandemi (2020–2021) | 179 | 669 | 2.369 |
| Sesudah pandemi (2022–2025) | 440 | 1.063 | 5.306 |

**Struktur ringkas (graf gabungan).** 44 komponen terhubung; komponen terbesar 1.998 simpul (93,6%); diameter 9 dan rata-rata panjang jalur 3,48 (pada komponen terbesar); rata-rata clustering 0,71; derajat rata-rata 12,7 (maks. 121).

**Data yang hilang atau tidak lengkap.**

- Dari 1.263 judul film unik di kategori "Film Indonesia tahun 2016–2025" (1.270 entri; 7 film masuk kategori dua tahun), 161 tidak memiliki infobox film sehingga tidak masuk. Jumlahnya naik pada 2023–2025 (29, 30, dan 68 film).
- 36 film tidak mencantumkan pemeran di infobox (daftarnya di `1_pengumpulan_data/hasil/bersih/cek_infobox.csv`), sehingga hanya sutradaranya yang masuk.
- `studio_utama` kosong untuk 131 orang karena infobox filmnya tidak mencantumkan studio.
- Hanya sutradara dan maksimal 6 pemeran per film; penulis, produser, kru, dan pemeran di luar 6 teratas tidak tercakup.
- Nama studio tidak dinormalisasi (mis. "Starvision Plus" dan "Kharisma Starvision Plus" tercatat terpisah).

**Apakah ada informasi sensitif?** Tidak. Dataset hanya memuat kredit film yang dipublikasikan (nama, peran, judul, tahun, studio). Tidak ada agama, afiliasi politik, kesehatan, orientasi seksual, kontak, atau tahun lahir di berkas dataset. Nama tidak dianonimkan karena simpul adalah figur publik dalam kredit resmi film.

**Anak di bawah umur.** Orang yang berusia di bawah 19 tahun pada tahun rilis film menurut Wikidata (P569) dikeluarkan dari baris film tersebut: 143 orang di `ambil_data.py` dan 2 orang tambahan setelah penyatuan entitas. Usia 1.517 dari 2.851 orang di data bersih tidak dapat diperiksa (tidak punya halaman Wikipedia atau data lahir di Wikidata); lihat bagian Keterbatasan.

## 3. Proses pengumpulan

- **Sumber dan alat**: MediaWiki API `id.wikipedia.org/w/api.php` dan Wikidata API `www.wikidata.org/w/api.php`, diakses dengan Python (`requests`) melalui `1_pengumpulan_data/ambil_data.py`. Tidak ada *scraping* HTML.
- **Alur**:
  - (A) mengambil daftar anggota *Kategori:Film Indonesia tahun T* untuk T = 2016–2025 (`list=categorymembers`);
  - (B) mengambil wikitext tiap artikel (`prop=revisions`, 50 judul per permintaan), lalu membaca kolom infobox `director/sutradara`, `starring/pemeran` (semua nama beserta nomor urutnya), dan `studio/production_companies`;
  - (C) menyamakan nama lewat redirect Wikipedia dan mengambil tahun lahir dari Wikidata untuk filter usia.
- **Etika permintaan**: User-Agent berisi nama program dan tautan repositori; jeda 2 detik setiap permintaan; menunggu dan mencoba ulang bila mendapat HTTP 429; bila tetap gagal, program berhenti dengan pesan error.
- **Waktu**: semua data diambil pada 27 Desember 2026 (±10 menit).
- **Cakupan waktu data**: film rilis 2016–2025 sesuai kategori Wikipedia.
- **Sampling**: bukan sampel; seluruh anggota kategori diambil. Keterwakilan mengikuti kelengkapan Wikipedia bahasa Indonesia.

## 4. Prapemrosesan, pembersihan, dan pelabelan

Di `ambil_data.py` (langkah C): penyamaan redirect (214 judul), penghapusan orang di bawah umur, dan penghapusan duplikat (film, orang, peran). Hasilnya 7.437 baris bersih dengan 2.851 orang.

Di `bersihkan.py` (sebelum proyeksi) dan `bentuk_jaringan.py` (proyeksi):

1. **Membuang 2 baris bukan nama orang** yang lolos parser infobox (`<small>(production controller)</small>` dan `name="Freya"`).
2. **Penyatuan entitas**: `ambil_data.py` membuat id `wiki:` hanya bila nama ditautkan di infobox film itu, sehingga orang yang sama di film lain tanpa tautan menjadi `nama:`. 134 id `nama:` digabung ke id `wiki:` dengan kunci nama yang sama (huruf kecil, tanpa spasi, tanda baca, dan keterangan disambiguasi), 2 varian ejaan `nama:` digabung, dan 15 alias ditetapkan manual (mis. Ody C. Harahap, Abu dan Tumming, serta Dominique Sanda yang tertaut ke halaman disambiguasi). Calon alias dicari dengan `cari_alias.py`, lalu diputuskan dari kecocokan peran, judul film, studio, dan rekan main.
3. **Cek ulang usia** untuk orang hasil penggabungan (209 baris): tahun lahir diambil lagi dari Wikidata dengan aturan dan jeda yang sama; 2 baris dibuang. Tahun lahir tidak masuk `nodes.csv` maupun `edges.csv`; hasil pengecekan hanya tersimpan di komputer pembuat dan tidak dipublikasikan. Nama orang di bawah umur di data mentah diganti `[di bawah umur]`; 2 orang yang baru terdeteksi pada langkah ini dikeluarkan mulai dari `film_orang_siap.csv`.
4. **Batas 6 pemeran**: semua sutradara tetap diambil, sedangkan pemeran hanya yang berada di urutan 1–6 infobox (1.413 baris pemeran di luar batas dibuang). Posisi pemeran yang dibuang karena di bawah umur tidak digantikan oleh pemeran urutan ke-7.
5. **Proyeksi dan pembobotan**: setiap film menjadi *clique* antarorang di dalamnya; `weight` = jumlah film bersama.
6. **Validasi otomatis**: id unik, tanpa *self-loop*, tanpa sisi duplikat, semua ujung sisi terdaftar sebagai simpul, dan tidak ada dua id berlabel sama setelah normalisasi. Rincian ada di `1_pengumpulan_data/hasil/bersih/log_penyatuan_entitas.json`.

Data mentah (`1_pengumpulan_data/hasil/mentah/`) dan data bersih (`1_pengumpulan_data/hasil/bersih/`) disimpan sehingga setiap langkah dapat diulang.

## 5. Penggunaan

**Sudah dipakai untuk**: analisis dasar wajib mata kuliah (statistik dasar, distribusi derajat, empat sentralitas, Louvain dan Girvan–Newman, visualisasi) dan analisis perubahan struktur pada tiga periode; lihat `notebook.ipynb`.

**Penggunaan yang cocok**: studi jaringan kolaborasi industri kreatif, perbandingan dengan jaringan film negara lain, pengujian algoritma komunitas dan sentralitas pada graf berbobot bertanggal, analisis temporal kolaborasi, dan materi ajar SNA.

**Penggunaan yang tidak disarankan**: menilai kualitas, popularitas, atau nilai komersial seseorang; menyimpulkan hubungan pribadi di luar kredit film; profiling individu; menganggap dataset mewakili *seluruh* industri film Indonesia.

**Keterbatasan dan potensi bias**:

- *Kelengkapan Wikipedia*: film populer dan produksi studio besar lebih mungkin memiliki artikel dan infobox lengkap; film independen, dokumenter, dan regional kurang terwakili. Film tanpa infobox meningkat pada 2023–2025, sehingga periode sesudah pandemi cenderung kurang lengkap.
- *Batas 6 pemeran*: kolaborasi pemeran pendukung di luar 6 teratas tidak tercakup. Urutan pemeran mengikuti infobox, bukan ukuran resmi besar-kecilnya peran.
- *Artefak proyeksi*: setiap film menjadi *clique*, sehingga clustering tinggi (graf acak dengan susunan film yang sama punya clustering 0,704, hampir sama dengan 0,710 pada data asli) dan banyak simpul berderajat tepat 6 (satu film berisi 1 sutradara + 6 pemeran).
- *Periode tidak sama panjang*: periode selama pandemi hanya 2 tahun (179 film), sehingga perbandingan antarperiode sebaiknya memakai ukuran yang tidak bergantung pada ukuran jaringan (mis. modularity, rata-rata panjang jalur, porsi komponen terbesar).
- *Penyatuan entitas*: berbasis kecocokan nama; masih mungkin ada dua orang berbeda bernama sama (bila salah satunya tanpa halaman Wikipedia) atau satu orang dengan ejaan sangat berbeda yang belum digabung.
- *Filter usia tidak sempurna*: 1.517 orang tidak dapat diperiksa usianya; anak di bawah umur tanpa data lahir mungkin masih tercantum.
- *Studio*: diambil dari studio pertama di infobox, tanpa normalisasi nama.

## 6. Distribusi

- **Format**: CSV (UTF-8) dan JSON sesuai struktur berkas standar korpus kelas; tambahan GEXF untuk Gephi (`3_visualisasi_dan_laporan/gephi/jaringan_film_indonesia.gexf`).
- **Lokasi**: repositori GitHub kelompok `RanzyahAdinata/Kelompok10-JejaringFilmIndonesia-TUBES_AJS`; rencana deposit ke Zenodo atau Mendeley Data (DOI) bila terpilih dalam jalur publikasi.
- **Lisensi**: **CC BY-SA 4.0**. Teks Wikipedia berlisensi CC BY-SA 4.0 (share-alike) dan Wikidata CC0 1.0, sehingga dataset dirilis dengan lisensi yang sama dan mencantumkan Wikipedia bahasa Indonesia sebagai sumber.
- **Cara mengutip**: Kelompok 10 AJS Telkom University (2026). *Jejaring Kolaborasi Perfilman Indonesia 2016–2025* [dataset]. CC BY-SA 4.0.

## 7. Pemeliharaan

- **Pemelihara**: anggota Kelompok 10 (kontak melalui *issue* repositori GitHub).
- **Pembaruan**: dataset adalah *snapshot* Wikipedia per 27 Desember 2026. Versi baru dapat dibuat dengan menghapus `1_pengumpulan_data/hasil/bersih/film_orang.csv`, lalu menjalankan ulang `notebook.ipynb`; perubahan dicatat di riwayat Git dan `metadata.json` (`tanggal_dibuat`).
- **Koreksi**: kesalahan penyatuan entitas atau data dapat dilaporkan lewat *issue*; alias manual ditambahkan di `ALIAS_MANUAL` pada `1_pengumpulan_data/bersihkan.py` agar terdokumentasi.
- **Penghapusan data**: bila seseorang meminta namanya dihapus, barisnya dibuang dari `1_pengumpulan_data/hasil/bersih/film_orang.csv` dan seluruh berkas dibangun ulang.
- **Kontribusi**: pengembangan (mis. menambah penulis/produser atau normalisasi nama studio) dipersilakan melalui *pull request* dengan dokumentasi perubahan.

## Referensi

- Dadlani, A., Vo, V., Khemka, A., dkk. (2024). Leading by the nodes: A survey of film industry network analysis and datasets. *Applied Network Science*, 9(1), 76. doi:10.1007/s41109-024-00673-9
- Gebru, T., Morgenstern, J., Vecchione, B., dkk. (2021). Datasheets for datasets. *Communications of the ACM*, 64(12), 86–92. doi:10.1145/3458723
