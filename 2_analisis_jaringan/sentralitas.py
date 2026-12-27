"""Empat ukuran sentralitas dan figur jembatan (Rumusan Masalah 2, PIC: Resan)."""
import os
import sys
from collections import Counter

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

FOLDER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(FOLDER)
HASIL_DIR = os.path.join(FOLDER, "hasil")
UKURAN = ["degree", "closeness", "betweenness", "eigenvector"]


def hitung_sentralitas(G, simpan=True):
    """Menghitung empat sentralitas (tanpa bobot). Mengembalikan satu tabel per tokoh.

    Degree dan betweenness dihitung pada seluruh graf. Closeness dan eigenvector
    dihitung pada komponen terbesar, sehingga kosong untuk tokoh di luar komponen itu.
    Normalisasi: degree dibagi N-1; betweenness dibagi (N-1)(N-2)/2 dengan N seluruh
    simpul; closeness = (n-1)/jumlah jarak dengan n simpul komponen terbesar;
    eigenvector dinormalkan sehingga jumlah kuadratnya 1.
    """
    besar = G.subgraph(max(nx.connected_components(G), key=len))
    df = pd.DataFrame({
        "label": dict(G.nodes(data="label")),
        "peran": dict(G.nodes(data="peran")),
        "jumlah_rekan": dict(G.degree()),
        "degree": nx.degree_centrality(G),
        "closeness": nx.closeness_centrality(besar),
        "betweenness": nx.betweenness_centrality(G),
        "eigenvector": nx.eigenvector_centrality(besar, max_iter=1000),
    })
    df.index.name = "id"
    for u in UKURAN:
        df["rank_" + u] = df[u].rank(ascending=False, method="min")
    df = df.sort_values("betweenness", ascending=False)
    if simpan:
        os.makedirs(HASIL_DIR, exist_ok=True)
        df.to_csv(os.path.join(HASIL_DIR, "sentralitas.csv"))
    return df


def sepuluh_teratas(df, n=10, simpan=True):
    """Daftar n tokoh teratas untuk tiap ukuran, berdampingan."""
    kolom = {}
    for u in UKURAN:
        atas = df.nlargest(n, u)
        kolom[u] = [f"{l} ({v:.4f})" for l, v in zip(atas["label"], atas[u])]
    tabel = pd.DataFrame(kolom, index=range(1, n + 1))
    tabel.index.name = "peringkat"
    if simpan:
        tabel.to_csv(os.path.join(HASIL_DIR, "top10_sentralitas.csv"))
    return tabel


def korelasi_spearman(df, simpan=True):
    """Korelasi Spearman antarukuran pada tokoh di komponen terbesar."""
    kor = df[UKURAN].dropna().corr(method="spearman")
    if simpan:
        kor.to_csv(os.path.join(HASIL_DIR, "korelasi_spearman.csv"))
    return kor


def _partisipasi(G, partisi, simpul):
    """Koefisien partisipasi (0 = semua rekan di satu komunitas, mendekati 1 = rekan
    tersebar merata di banyak komunitas) dan jumlah komunitas di antara para rekannya."""
    jumlah = Counter(partisi[r] for r in G[simpul])
    total = sum(jumlah.values())
    return 1 - sum((x / total) ** 2 for x in jumlah.values()), len(jumlah)


def _cabang_terputus(G, simpul):
    """Akibat bila `simpul` dihapus dari komponen terbesar: banyak tokoh yang terlepas, dan
    betweenness yang berasal dari pasangan tokoh yang menjadi terpisah. Semua lintasan
    pasangan itu pasti melewati `simpul`, jadi sumbangannya dapat dihitung persis."""
    H = G.subgraph(max(nx.connected_components(G), key=len)).copy()
    H.remove_node(simpul)
    ukuran = [len(k) for k in nx.connected_components(H)]
    n, N = sum(ukuran), G.number_of_nodes()
    pasangan = (n ** 2 - sum(u ** 2 for u in ukuran)) / 2
    return n - max(ukuran), pasangan / ((N - 1) * (N - 2) / 2)


def figur_jembatan(df, G, partisi, n=10, batas=50, simpan=True):
    """Figur jembatan: betweenness tinggi, tetapi degree relatif rendah.

    Syarat: masuk `batas` besar betweenness DAN berada di luar `batas` besar degree.
    Diurutkan menurut selisih = rank degree - rank betweenness, diambil n teratas.
    Jenisnya ditentukan dari porsi_cabang, yaitu bagian betweenness yang berasal dari
    kelompok kecil yang hanya tersambung ke inti jaringan lewat tokoh itu:
    - "gerbang cabang"  : porsi_cabang >= 0,5;
    - "penghubung inti" : porsi_cabang < 0,5, menjadi jalur pintas di dalam inti jaringan.
    `partisi` (Louvain) dipakai untuk melihat sebaran komunitas para rekannya.
    """
    # 1. Saring: betweenness masuk papan atas, degree tidak
    betweenness_tinggi = df["rank_betweenness"] <= batas
    degree_rendah = df["rank_degree"] > batas
    jembatan = df[betweenness_tinggi & degree_rendah].copy()

    # 2. Urutkan menurut selisih peringkat, ambil n teratas
    jembatan["selisih"] = jembatan["rank_degree"] - jembatan["rank_betweenness"]
    jembatan = jembatan.sort_values("selisih", ascending=False).head(n)
    kolom_rank = ["rank_degree", "rank_betweenness", "selisih"]
    jembatan[kolom_rank] = jembatan[kolom_rank].astype(int)

    # 3. Periksa tiap tokoh satu per satu, lalu tentukan jenisnya
    rincian = []
    for tokoh in jembatan.index:
        partisipasi, komunitas_rekan = _partisipasi(G, partisi, tokoh)
        simpul_terputus, betweenness_cabang = _cabang_terputus(G, tokoh)
        porsi_cabang = betweenness_cabang / jembatan.loc[tokoh, "betweenness"]
        if porsi_cabang >= 0.5:
            jenis = "gerbang cabang"
        else:
            jenis = "penghubung inti"
        rincian.append({"partisipasi": partisipasi,
                        "komunitas_rekan": komunitas_rekan,
                        "simpul_terputus": simpul_terputus,
                        "porsi_cabang": porsi_cabang,
                        "jenis": jenis})
    rincian = pd.DataFrame(rincian, index=jembatan.index)

    # 4. Gabungkan, pilih kolom yang ditampilkan, simpan
    kolom = ["label", "peran", "jumlah_rekan", "betweenness"] + kolom_rank
    jembatan = jembatan[kolom].join(rincian)
    if simpan:
        jembatan.to_csv(os.path.join(HASIL_DIR, "figur_jembatan.csv"))
    return jembatan


def peringkat_tanpa_film(G, tokoh, film):
    """Peringkat betweenness `tokoh` bila keterlibatannya di satu film dihapus. Yang dihapus hanya
    sisi yang seluruhnya berasal dari film itu; sisi dari film lain tetap ada."""
    H = G.copy()
    H.remove_edges_from([(tokoh, r) for r in G[tokoh] if G[tokoh][r]["film_bersama"] == film])
    betweenness = pd.Series(nx.betweenness_centrality(H))
    return int(betweenness.rank(ascending=False, method="min")[tokoh])


def plot_degree_betweenness(df, jembatan):
    """Plot degree vs betweenness dengan figur jembatan ditandai."""
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.scatter(df["jumlah_rekan"], df["betweenness"], s=14, alpha=0.4, label="Tokoh lain")
    for jenis, warna, bentuk in [("penghubung inti", "crimson", "o"),
                                 ("gerbang cabang", "darkorange", "^")]:
        d = jembatan[jembatan["jenis"] == jenis]
        ax.scatter(d["jumlah_rekan"], d["betweenness"], s=45, color=warna, marker=bentuk,
                   label=f"Figur jembatan ({jenis})")
    nama = pd.concat([jembatan, df.nlargest(5, "betweenness"), df.nlargest(2, "degree")])
    nama = nama[~nama.index.duplicated()]
    # label yang berdekatan digeser ke kiri atau ke bawah agar tidak bertumpuk
    geser = {"Hans de Kraker": (-6, -3, "right"), "Chairun Nissa": (-6, -6, "right"),
             "Prisia Nasution": (-6, 3, "right"), "Nayato Fio Nuala": (6, -10, "left"),
             "Maxime Bouttier": (6, -10, "left")}
    for r in nama.itertuples():
        x, y, rata = geser.get(r.label, (6, 4, "left"))
        ax.annotate(r.label, (r.jumlah_rekan, r.betweenness), fontsize=8, ha=rata,
                    xytext=(x, y), textcoords="offset points")
    ax.set_xlim(right=df["jumlah_rekan"].max() * 1.18)
    ax.set_xlabel("Jumlah rekan (degree)")
    ax.set_ylabel("Betweenness centrality")
    ax.set_title("Degree vs Betweenness Jejaring Perfilman Indonesia 2016–2025")
    ax.legend()
    fig.tight_layout()
    path = os.path.join(HASIL_DIR, "degree_vs_betweenness.png")
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return path


if __name__ == "__main__":
    sys.path.append(os.path.join(ROOT, "3_visualisasi_dan_laporan"))
    from karakterisasi import deteksi_louvain
    from statistik_awal import buat_graf

    G = buat_graf()
    df = hitung_sentralitas(G)
    pd.set_option("display.width", 200, "display.max_columns", 20)
    print(sepuluh_teratas(df).to_string())
    print(korelasi_spearman(df).round(3))
    partisi, _ = deteksi_louvain(G)  # seed 42, sama dengan partisi Rumusan Masalah 3
    jembatan = figur_jembatan(df, G, partisi)
    print(jembatan.reset_index(drop=True).to_string())
    print(plot_degree_betweenness(df, jembatan))
