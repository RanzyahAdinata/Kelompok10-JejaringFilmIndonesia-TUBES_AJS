"""Struktur lanjutan: small-world dan distribusi derajat (Rumusan Masalah 1).

Keluaran di hasil/: uji_small_world.csv, uji_small_world.png, uji_power_law.csv, distribusi_derajat.png
"""
import os
import sys
import warnings
from itertools import combinations

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
import powerlaw
from scipy.sparse.csgraph import shortest_path

FOLDER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(FOLDER)
HASIL_DIR = os.path.join(FOLDER, "hasil")
FILE_FILM_ORANG = os.path.join(ROOT, "1_pengumpulan_data", "hasil", "bersih", "film_orang_siap.csv")
SEED = 42


def _ukur(G):
    """Clustering di seluruh graf; panjang lintasan dan diameter di komponen terbesar (tanpa bobot)."""
    besar = G.subgraph(max(nx.connected_components(G), key=len))
    jarak = shortest_path(nx.to_scipy_sparse_array(besar, weight=None, format="csr"), unweighted=True)
    n = len(besar)
    return {"sisi": G.number_of_edges(), "clustering": nx.average_clustering(G),
            "transitivity": nx.transitivity(G), "panjang_lintasan": jarak.sum() / (n * (n - 1)),
            "diameter": jarak.max(), "persen_komponen_terbesar": 100 * n / G.number_of_nodes()}


def proyeksi(data):
    """Baris film-orang menjadi jaringan orang-orang; weight = jumlah film bersama."""
    R = nx.Graph()
    R.add_nodes_from(sorted(set(data["id"])))
    for _, anggota in data.drop_duplicates(["film", "id"]).groupby("film")["id"]:
        for u, v in combinations(anggota, 2):
            R.add_edge(u, v, weight=R[u][v]["weight"] + 1 if R.has_edge(u, v) else 1)
    return R


def acak_film_orang(seed, data=None):
    """Graf acak film-orang: jumlah orang per film dan jumlah film per orang dipertahankan,
    tetapi siapa bermain di film mana diacak, lalu diproyeksikan seperti data asli.
    Pembanding ini ikut membentuk kelompok lengkap per film, jadi menunjukkan seberapa besar
    clustering yang muncul hanya karena cara jaringan dibentuk."""
    if data is None:
        data = pd.read_csv(FILE_FILM_ORANG, keep_default_na=False)
    data = data.drop_duplicates(["film", "id"])
    rng = np.random.default_rng(seed)
    film, orang = data["film"].to_numpy(), data["id"].to_numpy().copy()
    ada = set(zip(film, orang))
    # tukar orang antara dua baris berkali-kali, kecuali bila membuat orang yang sama tercatat dua kali di satu film
    for a, b in rng.integers(0, len(film), size=(20 * len(film), 2)):
        baru = (film[a], orang[b]), (film[b], orang[a])
        if film[a] == film[b] or baru[0] in ada or baru[1] in ada:
            continue
        ada -= {(film[a], orang[a]), (film[b], orang[b])}
        ada |= set(baru)
        orang[a], orang[b] = orang[b], orang[a]
    return proyeksi(pd.DataFrame({"film": film, "id": orang}))


def uji_small_world(G, ulangan=5, simpan=True):
    """Bandingkan jaringan film dengan tiga graf acak (rata-rata `ulangan` graf, seed 42 dan seterusnya).
    sigma = (C / C_acak) / (L / L_acak); small-world bila jauh di atas 1 dengan L mendekati L_acak."""
    n, m = G.number_of_nodes(), G.number_of_edges()
    derajat = [d for _, d in G.degree()]

    def konfigurasi(seed):
        R = nx.Graph(nx.configuration_model(derajat, seed=seed))
        R.remove_edges_from(list(nx.selfloop_edges(R)))
        return R

    pembanding = {"Erdős–Rényi": lambda s: nx.gnm_random_graph(n, m, seed=s),
                  "Model konfigurasi": konfigurasi,
                  "Film–orang diacak": acak_film_orang}
    baris = {"Jaringan film": _ukur(G)}
    for nama, buat in pembanding.items():
        baris[nama] = pd.DataFrame([_ukur(buat(SEED + i)) for i in range(ulangan)]).mean().to_dict()
    tabel = pd.DataFrame(baris).T
    tabel.index.name = "graf"
    asli = tabel.loc["Jaringan film"]
    tabel["sigma"] = (asli["clustering"] / tabel["clustering"]) / (asli["panjang_lintasan"] / tabel["panjang_lintasan"])
    tabel.loc["Jaringan film", "sigma"] = np.nan
    if simpan:
        os.makedirs(HASIL_DIR, exist_ok=True)
        tabel.to_csv(os.path.join(HASIL_DIR, "uji_small_world.csv"))
    return tabel


def plot_small_world(tabel):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    label = [x.replace(" ", "\n", 1) for x in tabel.index]
    for ax, kolom, judul, fmt in [(axes[0], "clustering", "Rata-rata clustering (C)", "{:.3f}"),
                                  (axes[1], "panjang_lintasan", "Rata-rata panjang lintasan (L)", "{:.2f}")]:
        batang = ax.bar(label, tabel[kolom], color=["crimson"] + ["#9e9e9e"] * (len(tabel) - 1))
        ax.bar_label(batang, [fmt.format(v) for v in tabel[kolom]])
        ax.set_title(judul)
        ax.margins(y=0.12)
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    path = os.path.join(HASIL_DIR, "uji_small_world.png")
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return path


def uji_power_law(G, simpan=True):
    """Fit power law pada ekor distribusi derajat, lalu uji rasio likelihood terhadap distribusi lain.
    R < 0 berarti pembanding lebih cocok daripada power law; p < 0,05 berarti perbedaannya signifikan."""
    derajat = np.array([d for _, d in G.degree()])
    with warnings.catch_warnings():      # peringatan optimisasi internal paket powerlaw
        warnings.simplefilter("ignore")
        fit = powerlaw.Fit(derajat[derajat > 0], discrete=True, verbose=False)
        uji = {p: fit.distribution_compare("power_law", p, normalized_ratio=True)
               for p in ["lognormal", "exponential", "truncated_power_law"]}
    tabel = pd.DataFrame([{"pembanding": p, "R": R, "p": nilai_p,
                           "lebih_cocok": "power_law" if R > 0 else p, "signifikan": nilai_p < 0.05}
                          for p, (R, nilai_p) in uji.items()]).set_index("pembanding")
    ringkas = {"median": float(np.median(derajat)), "rata_rata": float(derajat.mean()), "maks": int(derajat.max()),
               "modus": int(np.bincount(derajat).argmax()), "simpul_modus": int(np.bincount(derajat).max()),
               "alpha": float(fit.power_law.alpha), "galat_alpha": float(fit.power_law.sigma),
               "xmin": int(fit.power_law.xmin), "simpul_ekor": int((derajat >= fit.power_law.xmin).sum())}
    if simpan:
        os.makedirs(HASIL_DIR, exist_ok=True)
        tabel.assign(alpha=ringkas["alpha"], xmin=ringkas["xmin"]).to_csv(os.path.join(HASIL_DIR, "uji_power_law.csv"))
    return fit, tabel, ringkas


def plot_distribusi_derajat(G, fit):
    """Kiri: P(k) semua simpul. Kanan: CCDF ekor beserta garis fit. Keduanya log-log."""
    derajat = np.array([d for _, d in G.degree()])
    k, jumlah = np.unique(derajat[derajat > 0], return_counts=True)
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
    ax[0].loglog(k, jumlah / len(derajat), "o", ms=4, alpha=0.7)
    ax[0].axvline(fit.power_law.xmin, color="gray", ls=":", label=f"awal ekor (k = {fit.power_law.xmin:.0f})")
    ax[0].set(title="Distribusi derajat P(k)", xlabel="Jumlah rekan k", ylabel="P(k)")
    fit.plot_ccdf(ax=ax[1], marker="o", ls="", ms=4, alpha=0.7, label="Data")
    fit.power_law.plot_ccdf(ax=ax[1], ls="--", color="darkorange", label=f"Power law (α = {fit.power_law.alpha:.2f})")
    fit.lognormal.plot_ccdf(ax=ax[1], color="crimson", label="Lognormal")
    ax[1].set(title=f"Ekor distribusi: P(K ≥ k) untuk k ≥ {fit.power_law.xmin:.0f}", xlabel="Jumlah rekan k", ylabel="P(K ≥ k)")
    for a in ax:
        a.legend()
        a.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    path = os.path.join(HASIL_DIR, "distribusi_derajat.png")
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return path


if __name__ == "__main__":
    sys.path.append(os.path.join(ROOT, "3_visualisasi_dan_laporan"))
    from statistik_awal import buat_graf

    G = buat_graf()
    tabel = uji_small_world(G)
    print(tabel.round(4).to_string())
    print(plot_small_world(tabel))
    fit, tabel_pl, ringkas = uji_power_law(G)
    print(tabel_pl.to_string(), ringkas, sep="\n")
    print(plot_distribusi_derajat(G, fit))
