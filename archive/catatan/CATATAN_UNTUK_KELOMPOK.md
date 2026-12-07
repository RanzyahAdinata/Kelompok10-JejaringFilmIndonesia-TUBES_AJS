# Catatan untuk Kelompok 10 (dari Resan)

Resan tidak punya akses *push* ke repo, jadi semua hasil ada di salinan lokal dan di arsip `serah_terima_resan.zip`. **Tolong Syahdan/Ranzyah yang meng-commit ke repo.** Semua angka dihitung dari **data penuh 2011–2025** (bukan pilot). `pipeline.py` dijalankan apa adanya pada 2 Desember 2026, ±75 menit.

## 1. Berkas baru (semuanya di root repo)

| Berkas | Isi | Tindakan |
|---|---|---|
| `jaringan.py` | Proyeksi film–orang → orang–orang, pembersihan tambahan, penyatuan entitas, validasi, ekspor dataset standar | commit |
| `dataset/nodes.csv` | 2.779 simpul: `id, label, peran, jumlah_film, tahun_pertama, studio_utama` | commit (berkas wajib) |
| `dataset/edges.csv` | 16.707 sisi: `source, target, weight, timestamp, tahun_terakhir, film_bersama` | commit (berkas wajib) |
| `dataset/edges_2011_2015.csv`, `edges_2016_2020.csv`, `edges_2021_2025.csv` | sisi per periode (untuk analisis temporal Ranzyah) | commit |
| `dataset/metadata.json` | metadata standar korpus (berarah=false, berbobot=true, lisensi CC BY-SA 4.0, dll.) | commit (berkas wajib) |
| `dataset/log_penyatuan_entitas.json` | log lengkap pembersihan dan peta penyatuan id | commit |
| `notebook.ipynb` | analisis lengkap bagian Resan, sudah dieksekusi (output tersimpan) | commit (berkas wajib) |
| `hasil_analisis/` | tabel CSV (top-10 tiap sentralitas, komunitas, GN, per periode), gambar PNG, `jaringan_film_indonesia.gexf`, `ringkasan_metrik.json` | commit |
| `hasil/mentah/*` dan `hasil/bersih/*` | keluaran pipeline untuk data penuh (`film_orang.csv`, `prapemrosesan.json`, `cek_umur_penyatuan.json`) | commit (agar notebook bisa dijalankan tanpa mengambil ulang) |
| `datasheet.md` + `datasheet.pdf` | draf datasheet 7 butir (Gebru dkk.) dengan angka nyata | commit; finalisasi bersama |
| `laporan/laporan_bagian_resan.md` (+ `.pdf`) | metodologi SNA, hasil, keterbatasan, kesimpulan, siap ditempel ke laporan | tidak wajib di-commit; untuk laporan akhir |
| `requirements.txt` | versi pustaka yang dipakai | commit |

## 2. Cara menjalankan ulang

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python pipeline.py            # hanya bila ingin mengambil ulang data (±75 menit, jeda 2 detik/permintaan)
python jaringan.py            # bangun dataset/ dari hasil/bersih/film_orang.csv (±10 detik)
jupyter nbconvert --to notebook --execute --inplace notebook.ipynb   # ±9 menit
```

- `jaringan.py` hanya mengakses internet bila ada id hasil penyatuan yang belum ada di `hasil/bersih/cek_umur_penyatuan.json` (untuk cek ulang usia di Wikidata). Bila cache itu ikut di-commit, proses berjalan *offline*.
- Notebook otomatis memakai data pilot bila `hasil/bersih/film_orang.csv` tidak ada (dan mencetak peringatan).
- Seed 42 di semua langkah acak, jadi hasilnya identik saat dijalankan ulang (sudah dicek: dua run memberi angka yang sama).

## 3. Angka utama (untuk slide/laporan)

- 2.779 simpul, 16.707 sisi, 1.571 film; density 0,0043; 55 komponen, LCC 2.580 simpul (92,8%); diameter 9; rata-rata jalur 3,53; clustering 0,712; σ small-world ≈ 160.
- Derajat: median 5, maks. 184; α = 2,65 (x_min = 20). Lognormal/*truncated power law* lebih cocok, jadi jaringan **bukan scale-free murni**.
- Louvain berbobot: Q = 0,455, 78 komunitas (24 di LCC). GN vs Louvain pada sampel per tahun: NMI 0,81–0,94.
- Top-5 degree: Reza Rahadian, Tio Pakusadewo, Hanung Bramantyo, Rizal Mantovani, Lukman Sardi.
- Top-5 betweenness: Reza Rahadian, Nayato Fio Nuala, Tio Pakusadewo, Rizal Mantovani, Ray Sahetapy.

## 4. Perlu perhatian, untuk Syahdan (pipeline & validasi data)

1. **Simpul ganda dari pipeline.** Id `wiki:` hanya terbentuk bila nama ditautkan *di film itu*. Orang yang sama di film lain tanpa tautan menjadi `nama:`, sehingga ±150 orang muncul dua kali. Ini sudah diperbaiki di `jaringan.py` (2.955 → 2.779 orang), **jadi angka proposal "2.955 simpul, 16.906 sisi" perlu diganti menjadi 2.779 dan 16.707.**
2. **Parser infobox meloloskan "nama" sampah.** Contohnya `Plain list` (templat `{{Plain list}}` tidak masuk `TEMPLATE_BUKAN_NAMA`; muncul di 20 baris pada 18 film, misalnya Dilan 1990), `startplainlist/endplainlist`, `producer=…`, `executive producer = …`, `name="Freya"`, serta potongan `Teuku Ryan (pemeran` + `lahir 1994)` karena tautan berisi koma dipecah. Semuanya dibuang/dirapikan di `jaringan.py`, tetapi sebaiknya parser di `pipeline.py` juga diperbaiki (tambahkan `plain list`, `startplainlist`, `endplainlist`, dan jangan memecah koma di dalam `[[...]]`). Akibat bug ini, film yang terdampak kehilangan satu slot pemeran ke-5.
3. **Alias manual** (13 id, di `ALIAS_MANUAL` dalam `jaringan.py`): Gareth Evans, Irham Acho Bahtiar, Mario Lawalata, Muhammad Yusuf (sutradara), Nunung, Ody (C.) Harahap, Abu, dan Tumming. Mohon cek ulang secara manual (bagian validasi entity resolution).
4. Satu redirect mengarah ke halaman disambiguasi (`wiki:gareth_evans_(disambiguasi)`), sudah ditangani lewat alias.
5. Data 2020 di `hasil/mentah` masih hasil pilot 15 Nov (pipeline melewati tahun yang sudah ada). Hasilnya sama-sama valid, hanya tanggal ambilnya berbeda (sudah dicatat di datasheet).
6. Nama studio belum dinormalisasi (mis. "Starvision Plus" vs "Kharisma Starvision Plus"; ada juga "Finisia Production (nama sebelumnya Makkita Cinema Production)"). Opsional untuk diperbaiki.

## 5. Untuk Ranzyah (temporal, Gephi, README)

- Masukan analisis temporal: `hasil_analisis/metrik_per_periode.csv` (statistik dasar, modularity, jumlah komunitas, top-5 betweenness per periode) dan `dataset/edges_<periode>.csv`.
- Gephi: buka `hasil_analisis/jaringan_film_indonesia.gexf`, layout ForceAtlas2, *Appearance → Nodes → Color: Partition `komunitas`*, *Size: Ranking `betweenness`*. Atribut lain yang tersedia: `degree`, `strength`, `closeness`, `eigenvector`, `partisipasi`, `peran`, `studio_utama`.
- README.md (ID/EN) dapat mengambil ringkasan dari `dataset/metadata.json` dan bagian 1–2 `datasheet.md`.

## 6. Perubahan dibanding proposal

- Proposal hanya menyebut 3 sentralitas; deskripsi mata kuliah mewajibkan 4, jadi **eigenvector sudah ditambahkan**.
- Girvan–Newman dijalankan pada sampel "jaringan satu tahun" (2015/2020/2025). Sampel "orang paling produktif" sudah dicoba, tetapi hasilnya berupa inti padat tanpa komunitas (Q ≈ 0,02), jadi tidak cocok sebagai pembanding.
- Betweenness dihitung **eksak** (tanpa aproksimasi; ±65 detik).

## 7. Catatan teknis

- Notebook dibangkitkan dari `../alat/buat_notebook.py` (di luar repo), dan teks interpretasinya ada di `../alat/interpretasi.json`. Bila notebook diubah langsung, generator ini tidak wajib dipakai lagi.
- PDF dibuat dengan `../alat/md_ke_pdf.sh` (pandoc → HTML → Chrome headless, A4, Times New Roman 12 pt).
