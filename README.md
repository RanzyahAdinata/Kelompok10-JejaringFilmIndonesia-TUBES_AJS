# Korpus Jejaring Kolaborasi Perfilman Indonesia (2016–2025)
# Indonesian Cinema Collaboration Network Corpus (2016–2025)

**Kelompok 10 — Analisis Jejaring Sosial (S1 Informatika, Telkom University)**
- Syahdan Rizqi Ruhendy (`103012330308`)
- Resan So (`103012400179`)
- Ranzyah Adinata Aldo Ala Alfreda (`103012430005`)

---

## Bahasa Indonesia

### Ringkasan Dataset
Dataset ini memetakan jejaring kolaborasi kreatif antara sutradara dan pemeran (6 pemeran utama teratas per infobox film) pada film Indonesia periode **2016–2025** yang dihimpun melalui MediaWiki API Wikipedia bahasa Indonesia dan diverifikasi usianya melalui Wikidata API (`P569`, batas usia ≥ 19 tahun saat rilis).

- **Graf Gabungan (2016–2025)**: **2.128 simpul**, **13.455 sisi**, **1.092 film**, *density* `0,005945`, komponen terbesar `1.994` simpul (`93,70%`), diameter `9`.
- **Tiga Sub-Periode Pandemi** (`1_pengumpulan_data/hasil/periode/`):
  - Sebelum pandemi (`2016–2019`): 1.291 simpul, 6.174 sisi, *modularity* `0,5836`
  - Selama pandemi (`2020–2021`): 671 simpul, 2.370 sisi, *modularity* `0,7616`
  - Sesudah pandemi (`2022–2025`): 1.064 simpul, 5.306 sisi, *modularity* `0,5366`
- **Lisensi**: `CC BY-SA 4.0` (mengikuti lisensi teks Wikipedia).

### Struktur Berkas Utama
- `nodes.csv` — daftar simpul (`id`, `label`, `peran`, `jumlah_film`, `tahun_pertama`, `studio_utama`)
- `edges.csv` — daftar sisi (`source`, `target`, `weight`, `timestamp`, `tahun_terakhir`, `film_bersama`)
- `metadata.json` — metadata terstruktur korpus
- `notebook.ipynb` — notebook analisis *reproducible*
- `1_pengumpulan_data/` — skrip pengumpulan, pembersihan, pembentukan graf, dan analisis antarperiode
- `2_analisis_jaringan/` — analisis struktur lanjutan dan empat ukuran sentralitas
- `3_visualisasi_dan_laporan/` — statistik awal, karakterisasi komunitas, visualisasi NetworkX & ekspor GEXF Gephi

### Cara Menggunakan
```bash
pip install -r requirements.txt
python 3_visualisasi_dan_laporan/statistik_awal.py
python 3_visualisasi_dan_laporan/karakterisasi.py
python 3_visualisasi_dan_laporan/visualisasi.py
```

### Cara Mengutip
> Kelompok 10 AJS (2026). *Korpus Jejaring Kolaborasi Perfilman Indonesia 2016–2025*. Program Studi S1 Informatika, Telkom University. https://github.com/RanzyahAdinata/Kelompok10-JejaringFilmIndonesia-TUBES_AJS

---

## English

### Dataset Summary
This dataset models the creative collaboration network between directors and actors (top 6 billed cast per film infobox) in Indonesian cinema from **2016 to 2025**, collected via the Indonesian Wikipedia MediaWiki API and age-filtered via Wikidata API (`P569`, minimum age 19 at release year).

- **Combined Network (2016–2025)**: **2,128 nodes**, **13,455 edges**, **1,092 films**, density `0.005945`, largest connected component `1,994` nodes (`93.70%`), diameter `9`.
- **Three Pandemic Sub-Periods** (`1_pengumpulan_data/hasil/periode/`):
  - Pre-pandemic (`2016–2019`): 1,291 nodes, 6,174 edges, modularity `0.5836`
  - Pandemic (`2020–2021`): 671 nodes, 2,370 edges, modularity `0.7616`
  - Post-pandemic (`2022–2025`): 1,064 nodes, 5,306 edges, modularity `0.5366`
- **License**: `CC BY-SA 4.0`.

### Repository Structure
- `nodes.csv` — node attributes (`id`, `label`, `peran`, `jumlah_film`, `tahun_pertama`, `studio_utama`)
- `edges.csv` — weighted undirected edges (`source`, `target`, `weight`, `timestamp`, `tahun_terakhir`, `film_bersama`)
- `metadata.json` — machine-readable corpus metadata
- `notebook.ipynb` — reproducible analysis notebook
- `1_pengumpulan_data/` — data collection, cleaning, graph projection, and temporal period analysis
- `2_analisis_jaringan/` — advanced topology and centrality analysis
- `3_visualisasi_dan_laporan/` — baseline statistics, community characterization, NetworkX visualizations, and Gephi GEXF export

### Quick Start
```bash
pip install -r requirements.txt
python 3_visualisasi_dan_laporan/statistik_awal.py
python 3_visualisasi_dan_laporan/karakterisasi.py
python 3_visualisasi_dan_laporan/visualisasi.py
```

### Citation
> Kelompok 10 AJS (2026). *Indonesian Cinema Collaboration Network Corpus 2016–2025*. Informatics Undergraduate Program, Telkom University. https://github.com/RanzyahAdinata/Kelompok10-JejaringFilmIndonesia-TUBES_AJS
