# 2. Analisis Jaringan (Resan)

Masukan: `../nodes.csv`, `../edges.csv`, `../1_pengumpulan_data/hasil/bersih/film_orang_siap.csv` (dari Syahdan).

| Tahap | Tugas (sesuai deskripsi tugas) | Berkas |
|---|---|---|
| 1 | Metode analisis | proposal Bab 7 |
| 2–3 | *Small-world* dan distribusi derajat (Rumusan Masalah 1) | `struktur.py`, bagian B di `../notebook.ipynb` |
| 2–3 | Empat sentralitas, 10 teratas, figur jembatan (Rumusan Masalah 2) | `sentralitas.py`, bagian B |
| 2–3 | Louvain, uji *seed*, Girvan–Newman, studio atau sutradara, GEXF (dasar Rumusan Masalah 3) | `komunitas.py`, bagian C |
| 3 | Pemeriksaan panjang periode (Rumusan Masalah 4) | `jendela_dua_tahun.py`, bagian E |

Status: **selesai**. Semua berkas bisa dijalankan langsung, misalnya `python 2_analisis_jaringan/struktur.py`.

## Keluaran di `hasil/`

| Berkas | Isi |
|---|---|
| `uji_small_world.csv`, `.png` | *clustering* dan panjang lintasan dibandingkan tiga jenis graf acak |
| `uji_power_law.csv`, `distribusi_derajat.png` | uji *power law* dan plot distribusi derajat |
| `sentralitas.csv` | empat ukuran dan peringkatnya untuk 2.128 tokoh |
| `top10_sentralitas.csv` | 10 tokoh teratas tiap ukuran |
| `korelasi_spearman.csv` | korelasi peringkat antarukuran (komponen terbesar) |
| `figur_jembatan.csv`, `degree_vs_betweenness.png` | 10 figur jembatan beserta jenisnya, dan plotnya |
| `ukuran_komunitas.csv`, `.png` | ukuran komunitas Louvain (K1 = terbesar; `id_louvain` = `komunitas_id` di bagian D) |
| `uji_seed_louvain.csv` | *modularity* dan NMI pada 10 *seed* |
| `girvan_newman_vs_louvain.csv`, `.png` | perbandingan pada jaringan 2019, 2020, dan 2025 |
| `pembentuk_komunitas.csv` | studio dan sutradara terbanyak pada 10 komunitas terbesar |
| `partisi_louvain.csv`, `jaringan_film_indonesia.gexf` | komunitas tiap orang, dan graf untuk Gephi dengan keempat sentralitas |
| `jendela_dua_tahun.csv` | struktur jaringan pada lima jendela 2 tahun |

## Definisi yang dipakai

- **Bobot**: sentralitas dan panjang lintasan dihitung tanpa bobot; Louvain memakai bobot (jumlah film bersama).
- **Graf acak film–orang**: jumlah orang per film dan jumlah film per orang dipertahankan, siapa bermain di film mana diacak.
- **Figur jembatan**: masuk 50 besar *betweenness* tetapi di luar 50 besar *degree*, diurutkan menurut selisih peringkat. Jenisnya "gerbang cabang" bila sedikitnya separuh *betweenness*-nya berasal dari kelompok kecil yang hanya tersambung ke inti lewat tokoh itu (`porsi_cabang` ≥ 0,5), selain itu "penghubung inti". Sebaran komunitas rekan memakai partisi Louvain seed 42.
