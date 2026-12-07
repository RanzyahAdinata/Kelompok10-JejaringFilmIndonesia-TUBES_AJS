# Datasheet: Jejaring Kolaborasi Perfilman Indonesia 2011–2025

**Kelompok 10 — Analisis Jejaring Sosial, S1 Informatika Telkom University (2026/2027)**\
Syahdan Rizqi Ruhendy · Resan So · Ranzyah Adinata Aldo Ala Alfreda\
Versi draf: 2 Desember 2026 · Lisensi: CC BY-SA 4.0 · Format mengikuti *Datasheets for Datasets* (Gebru dkk., 2021)

| Ringkasan | |
|---|---|
| Jenis graf | satu mode (orang–orang), tidak berarah, berbobot, bertanggal |
| Simpul / sisi | **2.779** orang / **16.707** sisi (density 0,0043) |
| Film sumber | 1.571 film ber-infobox, 2011–2025 |
| Berkas | `nodes.csv`, `edges.csv`, `edges_2011_2015.csv`, `edges_2016_2020.csv`, `edges_2021_2025.csv`, `metadata.json`, `notebook.ipynb` |
| Sumber | Wikipedia bahasa Indonesia (MediaWiki API), Wikidata (hanya untuk filter usia) |

## 1. Motivasi

**Untuk apa dataset dibuat?** Untuk memetakan jejaring kolaborasi kreatif (sutradara–pemeran) dalam industri film Indonesia 2011–2025 sehingga dapat dijawab: (1) siapa figur paling sentral dan siapa figur jembatan antarklaster produksi; (2) komunitas produksi apa yang terbentuk dan apakah lebih dibentuk oleh rumah produksi atau sutradara; (3) bagaimana struktur jejaring berubah antara 2011–2015, 2016–2020, dan 2021–2025 (termasuk masa pandemi).

**Mengapa jaringan ini belum tersedia?** Kajian jejaring industri film umumnya bertumpu pada basis data global (IMDb) dan berfokus pada Hollywood atau industri besar lain (Dadlani dkk., 2024). Repositori jaringan umum (SNAP, KONECT) tidak memuat korpus perfilman Indonesia. Dataset ini dibangun sendiri dari sumber terbuka berbahasa Indonesia dan didokumentasikan agar dapat dipakai ulang serta digabung ke korpus jejaring Indonesia mata kuliah.

**Siapa pembuat dan pendananya?** Kelompok 10 mata kuliah Analisis Jejaring Sosial (dosen: Assoc. Prof. Dr. Warih Maharani), tanpa pendanaan khusus.

## 2. Komposisi

**Simpul** — satu individu: sutradara atau salah satu dari **maksimal lima pemeran teratas** pada infobox film. Atribut:

| Kolom | Isi |
|---|---|
| `id` | `wiki:<judul_halaman>` bila punya halaman Wikipedia (78,4% simpul), selain itu `nama:<nama_ternormalisasi>` |
| `label` | nama yang paling sering tercantum (tanpa keterangan disambiguasi seperti "(pelawak)") |
| `peran` | `pemeran` (2.193), `sutradara` (510), `keduanya` (76) |
| `jumlah_film` | jumlah film unik 2011–2025 (median 1, maks. 54; 59,9% orang hanya tercatat di satu film; 170 orang ≥ 10 film) |
| `tahun_pertama` | tahun film pertama dalam rentang data (bukan tahun debut karier) |
| `studio_utama` | rumah produksi yang paling sering muncul di film-filmnya; kosong untuk 381 orang |

**Sisi** — dua orang pernah terlibat dalam film yang sama. `source < target` (leksikografis), tanpa *self-loop* dan tanpa duplikat. Atribut: `weight` = jumlah film bersama (93,7% sisi berbobot 1; maks. 13, Adipati Dolken–Rako Prijanto), `timestamp` = tahun film bersama pertama, `tahun_terakhir`, `film_bersama` (judul dipisah "; ").

**Subgraf per periode** (sisi dihitung ulang hanya dari film pada periode tersebut):

| Periode | Film | Simpul (termasuk terisolasi) | Sisi |
|---|---|---|---|
| 2011–2015 | 481 | 1.322 | 5.807 |
| 2016–2020 | 538 | 1.295 | 5.537 |
| 2021–2025 | 552 | 1.212 | 5.832 |

**Struktur ringkas (graf gabungan).** 55 komponen terhubung; komponen terbesar 2.580 simpul (92,8%); diameter 9 dan rata-rata panjang jalur 3,53 (pada komponen terbesar); rata-rata clustering 0,71; derajat rata-rata 12,0 (maks. 184).

**Data yang hilang / tidak lengkap.**
- 188 entri kategori film tidak memiliki infobox sehingga tidak masuk (proporsinya naik tajam di 2023–2025: 29, 30, dan 68 film), dari 1.775 entri kategori "Film Indonesia tahun …" (1.764 judul unik).
- 14,9% film tidak mencantumkan studio di infobox → `studio_utama` kosong untuk 381 orang.
- Hanya sutradara dan ≤ 5 pemeran per film; penulis, produser, kru, dan pemeran pendukung tidak tercakup.
- Nama studio tidak dinormalisasi (mis. "Starvision Plus" dan "Kharisma Starvision Plus" tercatat terpisah).

**Apakah ada informasi sensitif?** Tidak. Hanya kredit film yang dipublikasikan (nama, peran, judul, tahun, studio). Tidak ada agama, afiliasi politik, kesehatan, orientasi seksual, kontak, atau tahun lahir. Nama tidak dianonimkan karena simpul adalah figur publik dalam kredit resmi film.

**Anak di bawah umur.** Orang yang pada tahun rilis film berusia < 19 tahun menurut Wikidata (P569) dikeluarkan dari baris film tersebut: 208 orang pada `pipeline.py` + 1 orang tambahan setelah penyatuan entitas. Usia 1.463 dari 2.955 orang di data mentah tidak dapat diverifikasi (tidak ada halaman Wikipedia atau data lahir di Wikidata) — lihat Keterbatasan.

## 3. Proses pengumpulan

- **Sumber & alat**: MediaWiki API `id.wikipedia.org/w/api.php` dan Wikidata API `www.wikidata.org/w/api.php`, diakses dengan Python (`requests`) melalui `pipeline.py`. Tidak ada *scraping* HTML.
- **Alur**: (A) daftar anggota kategori *Kategori:Film Indonesia tahun T* untuk T = 2011–2025 (`list=categorymembers`); (B) wikitext bagian awal tiap artikel (`action=parse`, `section=0`), ekstraksi kolom infobox `director/sutradara`, `starring/pemeran` (5 pertama), `studio/production_companies`; (C) resolusi redirect untuk nama bertautan dan pengambilan tahun lahir dari Wikidata.
- **Etika permintaan**: User-Agent berisi nama program dan tautan repositori; jeda 2 detik setiap permintaan; *retry* dengan menunggu bila HTTP 429.
- **Waktu**: daftar judul diambil 15 November 2026; tahap B–C untuk data penuh dijalankan 2 Desember 2026 (±75 menit). Data tahun 2020 memakai hasil pilot 15 November 2026 (pipeline melewati tahun yang sudah ada).
- **Cakupan waktu data**: film rilis 2011–2025 sesuai kategori Wikipedia.
- **Sampling**: bukan sampel — seluruh anggota kategori diambil; keterwakilan mengikuti kelengkapan Wikipedia bahasa Indonesia.

## 4. Prapemrosesan, pembersihan, dan pelabelan

Di `pipeline.py` (tahap C): resolusi redirect (247 judul disamakan), penghapusan baris anak di bawah umur, dan penghapusan duplikat (film, orang, peran) → 8.128 baris bersih, 2.955 id orang.

Di `jaringan.py` (sebelum proyeksi):
1. **Membuang 29 baris bukan nama orang** yang lolos parser infobox: sisa templat (`Plain list`, `startplainlist`, `endplainlist`), kebocoran kolom lain (`producer=…`, `executive producer = …`, `<small>(production controller)</small>`, `name="…"`), dan potongan "lahir 1976)".
2. **Merapikan nama terpotong** "(pemeran" (3 nama) dan memecah satu entri "A dan B" menjadi dua orang.
3. **Penyatuan entitas tambahan**: pipeline membuat id `wiki:` hanya jika nama ditautkan di film itu, sehingga orang yang sama di film lain tanpa tautan menjadi `nama:`. 150 id `nama:` digabung ke id `wiki:` yang kuncinya sama (huruf kecil, tanpa spasi/tanda baca/keterangan disambiguasi), 5 varian ejaan `nama:` digabung, dan 13 alias diverifikasi manual (mis. tiga id untuk Gareth Evans, Irham Acho Bahtiar, Abu dan Tumming "artis Makassar"; dasar: kecocokan peran, judul, studio, dan rekan main). Hasilnya 2.955 → **2.779** orang.
4. **Cek ulang usia** untuk 157 id hasil penggabungan (baris yang dulunya `nama:` belum pernah dicek): tahun lahir diambil lagi dari Wikidata (aturan sama, jeda 2 detik), 1 baris dibuang; tahun lahir hanya disimpan sementara di cache lokal dan tidak masuk dataset.
5. **Proyeksi dan pembobotan**: setiap film menjadi *clique* antarorang di dalamnya; `weight` = jumlah film bersama.
6. **Validasi otomatis**: id unik, tanpa *self-loop*, tanpa sisi duplikat, semua ujung sisi terdaftar sebagai simpul, dan tidak ada dua id dengan label sama setelah normalisasi. Rincian ada di `dataset/log_penyatuan_entitas.json`.

Data mentah (`hasil/mentah/`) dan data bersih (`hasil/bersih/film_orang.csv`) disimpan sehingga setiap langkah dapat diulang.

## 5. Penggunaan

**Sudah dipakai untuk**: analisis dasar wajib mata kuliah (statistik dasar, distribusi derajat, empat sentralitas, Louvain dan Girvan–Newman, visualisasi) dan analisis temporal tiga periode — lihat `notebook.ipynb`.

**Penggunaan yang cocok**: studi jaringan kolaborasi/industri kreatif, perbandingan dengan jaringan film negara lain, pengujian algoritma komunitas dan sentralitas pada graf berbobot bertanggal, analisis temporal kolaborasi, materi ajar SNA.

**Penggunaan yang tidak disarankan**: menilai kualitas, popularitas, atau nilai komersial individu; menyimpulkan relasi pribadi di luar kredit film; profiling individu; menganggap dataset mewakili *seluruh* industri film Indonesia (lihat Keterbatasan).

**Keterbatasan dan potensi bias** yang perlu diperhatikan pengguna:
- *Bias kelengkapan Wikipedia*: film populer dan produksi studio besar lebih mungkin memiliki artikel dan infobox lengkap; film independen, dokumenter, dan regional kurang terwakili. Film tanpa infobox meningkat di 2023–2025 sehingga periode terakhir cenderung kurang lengkap.
- *Batas 5 pemeran*: kolaborasi pemeran pendukung tidak tercakup; derajat orang yang sering menjadi pemeran pendukung menjadi lebih rendah. Urutan pemeran mengikuti infobox, bukan ukuran resmi peran.
- *Artefak proyeksi*: setiap film menjadi *clique* sehingga clustering tinggi dan banyak simpul berderajat tepat 5.
- *Penyatuan entitas*: berbasis kecocokan nama; masih mungkin ada orang berbeda dengan nama sama (bila salah satunya tanpa halaman) atau satu orang dengan ejaan sangat berbeda yang belum digabung.
- *Filter usia tidak sempurna*: 1.463 orang di data mentah tidak dapat dicek usianya; anak di bawah umur tanpa data lahir mungkin masih tercantum.
- *Studio*: diambil dari studio pertama di infobox, tanpa normalisasi nama.

## 6. Distribusi

- **Format**: CSV (UTF-8) dan JSON sesuai struktur berkas standar korpus kelas; tambahan GEXF untuk Gephi (`hasil_analisis/jaringan_film_indonesia.gexf`).
- **Lokasi**: repositori GitHub kelompok `RanzyahAdinata/Kelompok10-JejaringFilmIndonesia-TUBES_AJS`; rencana deposit ke Zenodo/Mendeley Data (DOI) bila terpilih dalam jalur publikasi.
- **Lisensi**: **CC BY-SA 4.0**. Teks Wikipedia berlisensi CC BY-SA 4.0 (share-alike) dan Wikidata CC0 1.0; karena itu korpus wajib dirilis dengan lisensi yang sama dan mencantumkan Wikipedia bahasa Indonesia sebagai sumber.
- **Cara mengutip**: Kelompok 10 AJS Telkom University (2026). *Jejaring Kolaborasi Perfilman Indonesia 2011–2025* [dataset]. CC BY-SA 4.0.

## 7. Pemeliharaan

- **Pemelihara**: anggota Kelompok 10 (kontak melalui *issue* repositori GitHub).
- **Pembaruan**: dataset adalah *snapshot* Wikipedia per November–Desember 2026. Versi baru dapat dibuat dengan menjalankan ulang `pipeline.py` lalu `jaringan.py` dan `notebook.ipynb`; perubahan dicatat di riwayat Git dan `metadata.json` (`tanggal_dibuat`).
- **Koreksi**: kesalahan penyatuan entitas atau data dapat dilaporkan lewat *issue*; alias manual ditambahkan di `ALIAS_MANUAL` pada `jaringan.py` agar terdokumentasi.
- **Penghapusan data**: bila seseorang meminta namanya dihapus, barisnya dibuang dari `hasil/bersih/film_orang.csv` dan seluruh berkas dibangun ulang.
- **Kontribusi**: pengembangan (mis. menambah penulis/produser, normalisasi studio, perbaikan parser templat `Plain list`) dipersilakan melalui *pull request* dengan dokumentasi perubahan.

## Referensi

- Dadlani, A., Vo, V., Khemka, A., dkk. (2024). Leading by the nodes: A survey of film industry network analysis and datasets. *Applied Network Science*, 9(1), 76. doi:10.1007/s41109-024-00673-9
- Gebru, T., Morgenstern, J., Vecchione, B., dkk. (2021). Datasheets for datasets. *Communications of the ACM*, 64(12), 86–92. doi:10.1145/3458723
