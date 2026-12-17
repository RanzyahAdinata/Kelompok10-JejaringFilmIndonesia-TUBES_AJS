# 1. Pengumpulan Data (Syahdan)

## Tugas sesuai deskripsi tugas

| Tahap | Tugas | Berkas |
|---|---|---|
| 1 | Rancangan dataset; bukti kelayakan (pilot ≥50 simpul + perkiraan ukuran akhir) | `pilot.py`, gambar alur di `grafik.py` |
| 2 | Dataset mentah dan catatan kendala | `ambil_data.py` → `hasil/mentah/` |
| 2 | Prapemrosesan: pembersihan, penyatuan entitas, edge list | `hitung_rata_pemeran.py`, `bersihkan.py`, `bentuk_jaringan.py` |
| 2 | Draf datasheet | `../datasheet.pdf` (belum) |
| 3 | Analisis struktur dasar, distribusi derajat, *small-world* & *scale-free* (Rumusan Masalah 1) | `struktur.py`, bagian B di `../notebook.ipynb` |
| 3 | Dataset dan datasheet final, validasi alias manual | `../nodes.csv`, `../edges.csv`, `../metadata.json`, `../datasheet.pdf` |

## Daftar kode

| Berkas | Fungsi | Butuh internet? |
|---|---|---|
| `ambil_data.py` | Ambil judul, baca infobox, samakan redirect, keluarkan orang di bawah 19 tahun | Tidak, bila data 6 Des 2026 sudah ada |
| `pilot.py` | Sampel 50 film (2021-2025, seed 42), minimal 50 simpul, perkiraan ukuran akhir | Ya |
| `hitung_rata_pemeran.py` | Rata-rata pemeran di infobox (6,22 → batas 6) | Tidak |
| `bersihkan.py` | Buang bukan-orang, penyatuan entitas, 14 alias manual, batas 6 pemeran | Tidak |
| `bentuk_jaringan.py` | Proyeksi film–orang menjadi jaringan orang–orang, nodes/edges/metadata, 3 periode | Tidak |
| `grafik.py` | Gambar alur, film per tahun, sebaran jumlah pemeran | Tidak |
| `antarperiode.py` | Metrik dan grafik perbandingan sebelum, selama, dan sesudah pandemi (notebook bagian E) | Tidak |

## Urutan menjalankan (dari folder ini)

```
python ambil_data.py
python hitung_rata_pemeran.py
python bersihkan.py
python bentuk_jaringan.py
python grafik.py
```

`pilot.py` dijalankan terpisah karena mengambil data baru dari internet (bukti kelayakan Tahap 1).

## Hasil yang diharapkan (data 6 Desember 2026)

| | Simpul | Sisi |
|---|---|---|
| Gabungan 2016–2025 | 2.128 | 13.455 |
| Sebelum pandemi 2016–2019 | 1.291 | 6.174 |
| Selama pandemi 2020–2021 | 671 | 2.370 |
| Sesudah pandemi 2022–2025 | 1.064 | 5.306 |
