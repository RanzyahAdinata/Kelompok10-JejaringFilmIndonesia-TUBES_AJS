# 1. Pengumpulan Data (Syahdan)

## Alur

```
Wikipedia dan Wikidata (API resmi)
   │  ambil_data.py            judul → infobox → redirect → filter usia
   ▼
hasil/bersih/film_orang.csv
   │  bersihkan.py             buang bukan orang → satukan orang ganda → batas 6 pemeran
   ▼
hasil/bersih/film_orang_siap.csv
   │  bentuk_jaringan.py       film–orang menjadi orang–orang
   ▼
nodes.csv, edges.csv, metadata.json, hasil/periode/
```

## Kode, hasil, dan alasannya

| Kode | Hasil | Kenapa ada |
|---|---|---|
| `ambil_data.py` | `hasil/mentah/`, `film_orang.csv`, `prapemrosesan.json` | Tahap 2: dataset mentah |
| `hitung_rata_pemeran.py` | angka rata-rata (dicetak) | dasar batas 6 pemeran |
| `bersihkan.py` | `film_orang_siap.csv`, `log_penyatuan_entitas.json` | Tahap 2: pembersihan dan penyatuan entitas |
| `bentuk_jaringan.py` | `nodes.csv`, `edges.csv`, `metadata.json`, `hasil/periode/` | Tahap 2: edge list; berkas wajib |
| `grafik.py` | `hasil/gambar/` (alur, film per tahun, jumlah pemeran) | gambar untuk laporan |
| `antarperiode.py` | `metrik_per_periode.csv`, `perbandingan_periode.png` | Tahap 3: analisis perubahan antarperiode |
| `cari_alias.py` | `calon_alias.csv` | bukti alias manual di `bersihkan.py` |
| `cek_infobox.py` | `cek_infobox.csv` | bukti film yang datanya kosong memang kosong |
| `cek_angka_datasheet.py` | perbandingan angka (dicetak) | memastikan angka di datasheet benar |
| `pilot_15_november/` | 228 simpul, 523 sisi | Tahap 1: bukti kelayakan di proposal |

## Angka penting dan sumbernya (data 27 Desember 2026)

| Angka | Nilai | Sumber |
|---|---|---|
| Judul di kategori 2016–2025 | 1.263 judul (1.270 entri, 7 judul ada di dua tahun) | `judul_per_tahun.csv` |
| Film dipakai / tanpa infobox film | 1.102 / 161 | `prapemrosesan.json`, `film_dilewati_<tahun>.csv` |
| Nama disamakan lewat redirect | 214 | `prapemrosesan.json` |
| Orang di bawah 19 tahun dikeluarkan | 143, lalu 2 lagi setelah penyatuan | `prapemrosesan.json`, `log_penyatuan_entitas.json` |
| Usia tidak bisa dicek | 1.517 dari 2.851 orang | `prapemrosesan.json` |
| Rata-rata pemeran per film | 6,22 dari 1.066 film, menjadi batas 6 | `hitung_rata_pemeran.py` |
| Film tanpa pemeran di infobox | 36 | `cek_infobox.csv` |
| Id `nama:` digabung ke `wiki:` / alias manual | 134 / 15 | `log_penyatuan_entitas.json` |
| Jaringan gabungan | 2.134 simpul, 13.554 sisi | `metadata.json` |
| Sebelum pandemi (2016–2019) | 483 film, 1.303 simpul, 6.279 sisi | `metadata.json` |
| Selama pandemi (2020–2021) | 179 film, 669 simpul, 2.369 sisi | `metadata.json` |
| Sesudah pandemi (2022–2025) | 440 film, 1.063 simpul, 5.306 sisi | `metadata.json` |

## Urutan menjalankan (dari folder ini)

```
python ambil_data.py
python hitung_rata_pemeran.py
python bersihkan.py
python bentuk_jaringan.py
python grafik.py
```

Pemeriksaan (tidak mengubah dataset): `cari_alias.py`, `cek_infobox.py` (butuh internet), dan
`cek_angka_datasheet.py`.

`ambil_data.py` memakai ulang data yang sudah ada. Untuk mengambil data baru dari internet, hapus
`hasil/bersih/film_orang.csv` lalu jalankan ulang (sekitar 10 menit).

## Perlindungan data

- Nama orang di bawah 19 tahun diganti `[di bawah umur]` di `hasil/mentah/`.
- Tahun lahir tidak dipublikasikan. `cek_umur_penyatuan.json` hanya tersimpan lokal (`.gitignore`)
  dan dibuat otomatis oleh `bersihkan.py` (butuh internet pada run pertama).
