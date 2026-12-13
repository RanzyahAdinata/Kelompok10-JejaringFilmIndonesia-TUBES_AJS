"""
antarperiode.py  (Syahdan, Tahap 3: analisis tambahan / network dynamics)

Membandingkan struktur jaringan sebelum, selama, dan sesudah pandemi.
Setiap periode dibentuk dari film pada rentang tahunnya saja (hasil/periode/, dari bentuk_jaringan.py).

Karena ukuran ketiga jaringan berbeda, perbandingan utama memakai ukuran yang tidak terlalu
bergantung pada ukuran jaringan: porsi komponen terbesar, rata-rata panjang lintasan,
clustering, dan modularity.

Dipakai di notebook bagian E. Bisa juga dijalankan langsung:  python antarperiode.py
Keluaran: hasil/periode/metrik_per_periode.csv, hasil/gambar/perbandingan_periode.png
"""
import os

import pandas as pd
import networkx as nx
import community as community_louvain     # paket python-louvain
import matplotlib.pyplot as plt

import ambil_data as ad
import bentuk_jaringan as bj

SEED = 42
FOLDER_PERIODE = bj.FOLDER_PERIODE
FOLDER_GAMBAR = os.path.join(ad.FOLDER, "hasil", "gambar")


def graf_periode(awal, akhir):
    """Baca nodes dan edges satu periode menjadi graf NetworkX (tidak berarah, berbobot)."""
    simpul = pd.read_csv(os.path.join(FOLDER_PERIODE, f"nodes_{awal}_{akhir}.csv"))
    sisi = pd.read_csv(os.path.join(FOLDER_PERIODE, f"edges_{awal}_{akhir}.csv"))
    G = nx.Graph()
    for baris in simpul.itertuples(index=False):
        G.add_node(baris.id, label=baris.label)
    for baris in sisi.itertuples(index=False):
        G.add_edge(baris.source, baris.target, weight=int(baris.weight))
    return G


def metrik(G):
    """Metrik satu periode. Diameter dan panjang lintasan dihitung di komponen terbesar
    karena jaraknya tidak terdefinisi antara dua komponen yang terpisah."""
    komponen = list(nx.connected_components(G))
    terbesar = G.subgraph(max(komponen, key=len))

    partisi = community_louvain.best_partition(G, weight="weight", random_state=SEED)
    betweenness = nx.betweenness_centrality(G)          # tanpa bobot: jarak = jumlah langkah
    lima_teratas = sorted(betweenness, key=betweenness.get, reverse=True)[:5]

    return {
        "simpul": G.number_of_nodes(),
        "sisi": G.number_of_edges(),
        "density": nx.density(G),
        "derajat_rata_rata": 2 * G.number_of_edges() / G.number_of_nodes(),
        "jumlah_komponen": len(komponen),
        "persen_komponen_terbesar": 100 * terbesar.number_of_nodes() / G.number_of_nodes(),
        "diameter": nx.diameter(terbesar),
        "rata_rata_panjang_lintasan": nx.average_shortest_path_length(terbesar),
        "clustering_rata_rata": nx.average_clustering(G),
        "modularity": community_louvain.modularity(partisi, G, weight="weight"),
        "jumlah_komunitas": len(set(partisi.values())),
        "lima_betweenness_teratas": "; ".join(f"{G.nodes[u]['label']} ({betweenness[u]:.3f})" for u in lima_teratas),
    }


def tabel_periode():
    """Satu baris per periode."""
    baris = []
    for nama, (awal, akhir) in bj.PERIODE.items():
        hasil = metrik(graf_periode(awal, akhir))
        baris.append({"periode": f"{nama} ({awal}-{akhir})", **hasil})
    tabel = pd.DataFrame(baris).set_index("periode")
    tabel.to_csv(os.path.join(FOLDER_PERIODE, "metrik_per_periode.csv"))
    return tabel


def gambar_perbandingan(tabel):
    """Empat ukuran utama dalam empat grafik kecil, satu batang per periode."""
    ukuran = [("persen_komponen_terbesar", "Komponen terbesar (%)"),
              ("rata_rata_panjang_lintasan", "Rata-rata panjang lintasan"),
              ("clustering_rata_rata", "Clustering rata-rata"),
              ("modularity", "Modularity (Louvain)")]
    label = ["Sebelum\n2016-2019", "Selama\n2020-2021", "Sesudah\n2022-2025"]
    fig, axes = plt.subplots(1, 4, figsize=(14, 4))
    for ax, (kolom, judul) in zip(axes, ukuran):
        nilai = tabel[kolom].values
        ax.bar(label, nilai, color=["#257de0", "#f47230", "#2e7d32"])
        for x, v in zip(label, nilai):
            ax.text(x, v, f"{v:.2f}", ha="center", va="bottom", fontsize=10)
        ax.set_title(judul)
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    os.makedirs(FOLDER_GAMBAR, exist_ok=True)
    path = os.path.join(FOLDER_GAMBAR, "perbandingan_periode.png")
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return path


if __name__ == "__main__":
    tabel = tabel_periode()
    print(tabel.T)
    print("Gambar:", gambar_perbandingan(tabel))
