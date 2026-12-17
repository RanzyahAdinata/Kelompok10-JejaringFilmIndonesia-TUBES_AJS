"""
statistik_awal.py (Ranzyah, Tahap 2: Deskripsi awal struktur jaringan)

Membaca nodes.csv dan edges.csv menjadi graf NetworkX tidak berarah dan berbobot,
serta menghitung statistik dasar awal: jumlah simpul, jumlah sisi, density,
jumlah komponen terhubung, ukuran komponen terbesar, dan diameter komponen terbesar.

Keluaran: 3_visualisasi_dan_laporan/hasil/statistik_awal.csv
"""
import os
import pandas as pd
import networkx as nx

FOLDER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(FOLDER)
HASIL_DIR = os.path.join(FOLDER, "hasil")


def buat_graf(root=ROOT):
    """Membaca nodes.csv dan edges.csv menjadi graf NetworkX G."""
    nodes_df = pd.read_csv(os.path.join(root, "nodes.csv")).fillna("")
    edges_df = pd.read_csv(os.path.join(root, "edges.csv")).fillna("")

    G = nx.Graph()
    for r in nodes_df.itertuples(index=False):
        G.add_node(
            r.id,
            label=r.label,
            peran=r.peran,
            jumlah_film=int(r.jumlah_film),
            tahun_pertama=int(r.tahun_pertama),
            studio_utama=r.studio_utama,
        )
    for r in edges_df.itertuples(index=False):
        G.add_edge(
            r.source,
            r.target,
            weight=int(r.weight),
            timestamp=int(r.timestamp),
            tahun_terakhir=int(r.tahun_terakhir),
            film_bersama=r.film_bersama,
        )
    return G


def hitung_statistik_awal(G, simpan=True):
    """Menghitung statistik dasar struktur jaringan."""
    komponen = list(nx.connected_components(G))
    terbesar_nodes = max(komponen, key=len)
    terbesar = G.subgraph(terbesar_nodes)
    n = G.number_of_nodes()
    m = G.number_of_edges()

    data = [
        ("Jumlah simpul (nodes)", n),
        ("Jumlah sisi (edges)", m),
        ("Density", round(nx.density(G), 6)),
        ("Derajat rata-rata", round(2 * m / n, 4) if n else 0),
        ("Jumlah komponen terhubung", len(komponen)),
        ("Ukuran komponen terbesar (simpul)", len(terbesar_nodes)),
        ("Porsi komponen terbesar (%)", round(100 * len(terbesar_nodes) / n, 2) if n else 0),
        ("Diameter komponen terbesar", nx.diameter(terbesar)),
    ]
    df = pd.DataFrame(data, columns=["Metrik", "Nilai"])

    if simpan:
        os.makedirs(HASIL_DIR, exist_ok=True)
        df.to_csv(os.path.join(HASIL_DIR, "statistik_awal.csv"), index=False)
    return df


if __name__ == "__main__":
    G = buat_graf()
    df = hitung_statistik_awal(G)
    print(df.to_string(index=False))
