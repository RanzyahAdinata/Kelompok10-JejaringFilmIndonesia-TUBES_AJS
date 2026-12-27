"""
visualisasi.py (Ranzyah, Tahap 2 & Tahap 3: Visualisasi NetworkX & Ekspor Gephi)

1. Visualisasi awal NetworkX pada komponen terhubung terbesar (Tahap 2).
2. Ekspor berkas GEXF dengan atribut komunitas Louvain dan betweenness centrality
   untuk tata letak ForceAtlas2 di Gephi (Tahap 3).
3. Visualisasi akhir berbasis NetworkX: warna = komunitas Louvain, ukuran = betweenness.

Keluaran:
- 3_visualisasi_dan_laporan/hasil/visualisasi_awal_networkx.png
- 3_visualisasi_dan_laporan/hasil/visualisasi_jaringan.png
- 3_visualisasi_dan_laporan/gephi/jaringan_film_indonesia.gexf
"""
import os
from collections import Counter

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import networkx as nx

import karakterisasi as kr
import statistik_awal as sa

FOLDER = os.path.dirname(os.path.abspath(__file__))
HASIL_DIR = os.path.join(FOLDER, "hasil")
GEPHI_DIR = os.path.join(FOLDER, "gephi")
SEED = 42

PALET = [
    "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd",
    "#8c564b", "#e377c2", "#17becf", "#bcbd22", "#393b79",
]


def visualisasi_awal_networkx(G, out_path=None):
    """Visualisasi awal komponen terbesar menggunakan spring layout NetworkX."""
    if out_path is None:
        os.makedirs(HASIL_DIR, exist_ok=True)
        out_path = os.path.join(HASIL_DIR, "visualisasi_awal_networkx.png")

    komp = max(nx.connected_components(G), key=len)
    H = G.subgraph(komp)
    pos = nx.spring_layout(H, k=0.22, iterations=45, seed=SEED)
    deg = dict(H.degree())

    fig, ax = plt.subplots(figsize=(10, 7.5), dpi=180)
    ax.axis("off")
    nx.draw_networkx_edges(H, pos, ax=ax, width=0.25, alpha=0.18, edge_color="#90a4ae")
    sizes = [8 + 1.8 * deg[n] for n in H.nodes()]
    colors = ["#ef5350" if H.nodes[n].get("peran") in ("sutradara", "keduanya") else "#42a5f5" for n in H.nodes()]
    nx.draw_networkx_nodes(H, pos, ax=ax, node_size=sizes, node_color=colors, alpha=0.82, linewidths=0.2, edgecolors="white")
    ax.set_title(
        f"Visualisasi Awal Komponen Terbesar Jejaring Perfilman Indonesia ({H.number_of_nodes()} Simpul, {H.number_of_edges()} Sisi)",
        fontsize=11, fontweight="bold", pad=10,
    )
    fig.tight_layout()
    fig.savefig(out_path, dpi=180, facecolor="white")
    plt.close(fig)
    return out_path


def ekspor_gexf(G, partisi=None, betweenness=None, out_path=None):
    """Menambahkan atribut komunitas & betweenness ke G lalu mengekspor ke GEXF."""
    if partisi is None:
        partisi, _ = kr.deteksi_louvain(G, seed=SEED)
    if betweenness is None:
        betweenness = nx.betweenness_centrality(G)

    nomor = kr.nomor_komunitas(partisi)
    G_exp = G.copy()
    for n in G_exp.nodes():
        G_exp.nodes[n]["community"] = nomor[partisi[n]]
        G_exp.nodes[n]["betweenness"] = float(round(betweenness[n], 6))

    if out_path is None:
        os.makedirs(GEPHI_DIR, exist_ok=True)
        out_path = os.path.join(GEPHI_DIR, "jaringan_film_indonesia.gexf")
    nx.write_gexf(G_exp, out_path)
    return out_path


def visualisasi_jaringan(G, partisi=None, betweenness=None, out_path=None):
    """Visualisasi jaringan: warna = komunitas Louvain (10 besar), ukuran = betweenness centrality."""
    if partisi is None:
        partisi, _ = kr.deteksi_louvain(G, seed=SEED)
    if betweenness is None:
        betweenness = nx.betweenness_centrality(G)
    if out_path is None:
        os.makedirs(HASIL_DIR, exist_ok=True)
        out_path = os.path.join(HASIL_DIR, "visualisasi_jaringan.png")

    komp = max(nx.connected_components(G), key=len)
    H = G.subgraph(komp)
    pos = nx.spring_layout(H, k=0.22, iterations=60, seed=SEED)

    hitung_kom = Counter(partisi[n] for n in H.nodes())
    nomor = kr.nomor_komunitas(partisi)            # K1 = komunitas terbesar
    top_kom = list(nomor)[:len(PALET)]
    peta_warna = {cid: PALET[i] for i, cid in enumerate(top_kom)}

    node_colors = [peta_warna.get(partisi[n], "#cfd8dc") for n in H.nodes()]
    max_bet = max((betweenness[n] for n in H.nodes()), default=1.0) or 1.0
    node_sizes = [12 + 360 * (betweenness[n] / max_bet) for n in H.nodes()]

    fig, ax = plt.subplots(figsize=(11.5, 8.2), dpi=200)
    ax.axis("off")
    nx.draw_networkx_edges(H, pos, ax=ax, width=0.25, alpha=0.16, edge_color="#90a4ae")
    nx.draw_networkx_nodes(
        H, pos, ax=ax, node_color=node_colors, node_size=node_sizes,
        alpha=0.88, linewidths=0.35, edgecolors="white",
    )

    # nama hanya untuk 20 betweenness tertinggi; yang terlalu berdekatan dilewati supaya terbaca
    placed = []
    for n in sorted(H.nodes(), key=lambda x: betweenness[x], reverse=True)[:20]:
        x, y = pos[n]
        if all(((x - px) ** 2 + (y - py) ** 2) ** 0.5 > 0.14 for px, py in placed):
            ax.text(
                x, y + 0.025, H.nodes[n]["label"], fontsize=7.5, fontweight="bold",
                ha="center", va="bottom", color="#1a237e",
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.78),
            )
            placed.append((x, y))
            if len(placed) >= 10:
                break

    handles = [mpatches.Patch(color=peta_warna[cid], label=f"{nomor[cid]} ({hitung_kom[cid]} orang)") for cid in top_kom]
    handles.append(mpatches.Patch(color="#cfd8dc", label="Komunitas lain"))
    ax.legend(handles=handles, loc="lower left", fontsize=7.8, frameon=True, framealpha=0.9)
    ax.set_title(
        "Jejaring Kolaborasi Perfilman Indonesia 2016–2025 (Warna: Komunitas Louvain, Ukuran: Betweenness)",
        fontsize=11.5, fontweight="bold", pad=10,
    )
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, facecolor="white")
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    G = sa.buat_graf()
    partisi, mod = kr.deteksi_louvain(G)
    bet = nx.betweenness_centrality(G)
    print("Awal:", visualisasi_awal_networkx(G))
    print("GEXF:", ekspor_gexf(G, partisi, bet))
    print("Akhir:", visualisasi_jaringan(G, partisi, bet))
