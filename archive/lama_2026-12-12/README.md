# Jejaring Kolaborasi Perfilman Indonesia 2016–2025

[Bahasa Indonesia](#bahasa-indonesia) · [English](#english)

---

## Bahasa Indonesia

### Ringkasan dataset

Dataset jejaring kolaborasi sutradara dan pemeran film Indonesia yang dirilis 2016–2025, dibangun dari Wikipedia bahasa Indonesia melalui MediaWiki API. Dua orang terhubung bila pernah terlibat dalam film yang sama. Dari setiap film diambil sutradara dan 6 pemeran teratas di infobox (6 = rata-rata jumlah pemeran infobox, dibulatkan).

| | |
|---|---|
| Jenis graf | tidak berarah, berbobot, bertanggal |
| Simpul | 2.128 orang (sutradara/pemeran) |
| Sisi | 13.455 (weight = jumlah film bersama) |
| Film | 1.092 film ber-infobox |
| Periode | sebelum pandemi 2016–2019, selama pandemi 2020–2021, sesudah pandemi 2022–2025 |
| Sumber | Wikipedia bahasa Indonesia (CC BY-SA 4.0), Wikidata (CC0, hanya untuk filter usia) |
| Lisensi | CC BY-SA 4.0 |

Dataset dibuat oleh Kelompok 10 mata kuliah Analisis Jejaring Sosial, S1 Informatika Telkom University, 2026/2027.

### Isi repositori

| Berkas / folder | Isi |
|---|---|
| `dataset/nodes.csv` | simpul: `id`, `label`, `peran`, `jumlah_film`, `tahun_pertama`, `studio_utama` |
| `dataset/edges.csv` | sisi: `source`, `target`, `weight`, `timestamp`, `tahun_terakhir`, `film_bersama` |
| `dataset/nodes_<awal>_<akhir>.csv`, `dataset/edges_<awal>_<akhir>.csv` | jaringan per periode (2016_2019, 2020_2021, 2022_2025) |
| `dataset/metadata.json` | definisi simpul/sisi, jumlah, rentang waktu, sumber, lisensi |
| `dataset/log_penyatuan_entitas.json` | catatan pembersihan dan penyatuan entitas |
| `datasheet.pdf` / `datasheet.md` | dokumentasi dataset (motivasi, komposisi, pengumpulan, prapemrosesan, penggunaan, distribusi, pemeliharaan) |
| `notebook.ipynb` | analisis: statistik dasar, distribusi derajat, 4 sentralitas, Louvain vs Girvan–Newman, figur jembatan, metrik per periode, visualisasi |
| `pipeline.py` | pengambilan data dari MediaWiki API dan Wikidata API |
| `jaringan.py` | pembersihan, penyatuan entitas, proyeksi jaringan |
| `dataset.py` | membentuk dataset gabungan dan tiga periode (batas 6 pemeran) |
| `hasil/mentah/`, `hasil/bersih/` | data mentah dan data bersih hasil `pipeline.py` |
| `hasil_analisis/` | tabel, gambar, dan berkas GEXF (Gephi) hasil notebook |

### Cara memakai

**Memakai dataset saja** (tanpa menjalankan ulang):

```python
import pandas as pd
import networkx as nx

nodes = pd.read_csv("dataset/nodes.csv")
edges = pd.read_csv("dataset/edges.csv")
G = nx.from_pandas_edgelist(edges, "source", "target", edge_attr=["weight", "timestamp"])
G.add_nodes_from(nodes.set_index("id").to_dict("index").items())
print(G)
```

**Membangun ulang dari awal:**

```bash
pip install -r requirements.txt
python pipeline.py      # ambil data dari API (±1 jam, jeda 2 detik per permintaan)
python dataset.py       # bentuk dataset/ (gabungan + 3 periode)
```

Lalu buka `notebook.ipynb` dan jalankan **Kernel → Restart & Run All**. Catatan: `pipeline.py` melewati tahun yang file-nya sudah ada di `hasil/mentah/`; hapus file tersebut untuk mengambil ulang. Hasil dapat sedikit berbeda karena Wikipedia terus diperbarui (snapshot dataset ini: 6 Desember 2026).

### Etika

Data diambil hanya melalui API resmi Wikimedia dengan User-Agent yang jelas, jeda 2 detik, dan *retry* saat HTTP 429. Dataset hanya memuat kredit film publik. Orang yang berusia di bawah 19 tahun pada tahun rilis film (menurut Wikidata) dikeluarkan, dan tahun lahir tidak disimpan. Keterbatasan dan potensi bias dijelaskan di `datasheet.pdf`.

### Cara mengutip

> Kelompok 10 AJS Telkom University (2026). *Jejaring Kolaborasi Perfilman Indonesia 2016–2025* [dataset]. Lisensi CC BY-SA 4.0. https://github.com/RanzyahAdinata/Kelompok10-JejaringFilmIndonesia-TUBES_AJS

Mohon cantumkan juga Wikipedia bahasa Indonesia sebagai sumber data.

---

## English

### Dataset summary

A collaboration network of directors and cast members of Indonesian films released in 2016–2025, built from Indonesian-language Wikipedia via the MediaWiki API. Two people are connected if they worked on the same film. For each film, the director(s) and the top 6 cast members listed in the infobox are included (6 = average number of cast members in the infobox, rounded).

| | |
|---|---|
| Graph type | undirected, weighted, timestamped |
| Nodes | 2,128 people (directors/cast) |
| Edges | 13,455 (weight = number of shared films) |
| Films | 1,092 films with an infobox |
| Periods | pre-pandemic 2016–2019, pandemic 2020–2021, post-pandemic 2022–2025 |
| Sources | Indonesian Wikipedia (CC BY-SA 4.0), Wikidata (CC0, used only for the age filter) |
| License | CC BY-SA 4.0 |

Created by Group 10 of the Social Network Analysis course, Informatics (S1), Telkom University, 2026/2027.

### Repository contents

| File / folder | Content |
|---|---|
| `dataset/nodes.csv` | nodes: `id`, `label`, `peran` (role: director/cast/both), `jumlah_film` (number of films), `tahun_pertama` (first year), `studio_utama` (main studio) |
| `dataset/edges.csv` | edges: `source`, `target`, `weight`, `timestamp` (first shared year), `tahun_terakhir` (last shared year), `film_bersama` (shared films) |
| `dataset/nodes_<start>_<end>.csv`, `dataset/edges_<start>_<end>.csv` | per-period networks (2016_2019, 2020_2021, 2022_2025) |
| `dataset/metadata.json` | node/edge definitions, counts, time range, sources, license |
| `dataset/log_penyatuan_entitas.json` | cleaning and entity-resolution log |
| `datasheet.pdf` / `datasheet.md` | dataset documentation (in Indonesian) |
| `notebook.ipynb` | analysis: basic statistics, degree distribution, 4 centralities, Louvain vs Girvan–Newman, bridge figures, per-period metrics, visualization |
| `pipeline.py` | data collection from the MediaWiki and Wikidata APIs |
| `jaringan.py` | cleaning, entity resolution, network projection |
| `dataset.py` | builds the combined and per-period datasets (6-cast limit) |
| `hasil/mentah/`, `hasil/bersih/` | raw and cleaned data from `pipeline.py` |
| `hasil_analisis/` | tables, figures, and a GEXF file (Gephi) from the notebook |

### How to use

**Use the dataset only** (no rebuild needed):

```python
import pandas as pd
import networkx as nx

nodes = pd.read_csv("dataset/nodes.csv")
edges = pd.read_csv("dataset/edges.csv")
G = nx.from_pandas_edgelist(edges, "source", "target", edge_attr=["weight", "timestamp"])
G.add_nodes_from(nodes.set_index("id").to_dict("index").items())
print(G)
```

**Rebuild from scratch:**

```bash
pip install -r requirements.txt
python pipeline.py      # collect data from the APIs (~1 hour, 2-second delay per request)
python dataset.py       # build dataset/ (combined + 3 periods)
```

Then open `notebook.ipynb` and run **Kernel → Restart & Run All**. Note: `pipeline.py` skips years whose files already exist in `hasil/mentah/`; delete them to re-collect. Results may differ slightly because Wikipedia keeps changing (this dataset is a snapshot from 6 December 2026).

### Ethics

Data were collected only through the official Wikimedia APIs, with a descriptive User-Agent, a 2-second delay, and retries on HTTP 429. The dataset contains public film credits only. People younger than 19 in the film's release year (according to Wikidata) are excluded, and birth years are not stored. Limitations and potential biases are described in `datasheet.pdf`.

### How to cite

> Group 10 AJS Telkom University (2026). *Indonesian Film Collaboration Network 2016–2025* [dataset]. CC BY-SA 4.0 license. https://github.com/RanzyahAdinata/Kelompok10-JejaringFilmIndonesia-TUBES_AJS

Please also credit Indonesian Wikipedia as the data source.
