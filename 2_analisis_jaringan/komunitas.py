"""Deteksi komunitas (bagian C notebook, dasar Rumusan Masalah 3).

Louvain dan graf satu tahun memakai fungsi yang sama dengan bagian D
(3_visualisasi_dan_laporan/karakterisasi.py), jadi angkanya konsisten antarbagian.

Keluaran di hasil/: ukuran_komunitas.csv/.png, uji_seed_louvain.csv, pembentuk_komunitas.csv,
girvan_newman_vs_louvain.csv/.png, partisi_louvain.csv, jaringan_film_indonesia.gexf
"""
import os
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
from sklearn.metrics import adjusted_mutual_info_score as AMI
from sklearn.metrics import adjusted_rand_score as ARI
from sklearn.metrics import normalized_mutual_info_score as NMI

FOLDER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(FOLDER)
HASIL_DIR = os.path.join(FOLDER, "hasil")
FILE_FILM_ORANG = os.path.join(ROOT, "1_pengumpulan_data", "hasil", "bersih", "film_orang_siap.csv")
sys.path.append(os.path.join(ROOT, "3_visualisasi_dan_laporan"))
import karakterisasi as kr  # noqa: E402
import struktur  # noqa: E402

SEED = 42
TAHUN_SAMPEL = (2019, 2020, 2025)   # satu tahun dari tiap periode


def _simpan(tabel, nama, **opsi):
    os.makedirs(HASIL_DIR, exist_ok=True)
    tabel.to_csv(os.path.join(HASIL_DIR, nama), **opsi)


def ukuran_komunitas(G, partisi, simpan=True):
    """Satu baris per komunitas, terbesar dulu (K1, K2, ...). id_louvain = komunitas_id di bagian D."""
    besar = max(nx.connected_components(G), key=len)
    anggota = {}
    for u, k in partisi.items():
        anggota.setdefault(k, []).append(u)
    baris = []
    for i, (k, isi) in enumerate(sorted(anggota.items(), key=lambda x: len(x[1]), reverse=True), start=1):
        H = G.subgraph(isi)
        tokoh = max(isi, key=lambda u: H.degree(u, weight="weight"))
        baris.append({"komunitas": f"K{i}", "id_louvain": k, "ukuran": len(isi),
                      "persen": 100 * len(isi) / len(G), "di_komponen_terbesar": isi[0] in besar,
                      "density_internal": nx.density(H), "tokoh_utama": G.nodes[tokoh]["label"]})
    tabel = pd.DataFrame(baris).set_index("komunitas")
    if simpan:
        _simpan(tabel, "ukuran_komunitas.csv")
    return tabel


def plot_ukuran_komunitas(tabel):
    """Batang ukuran komunitas di komponen terbesar, diberi nama tokoh dengan kolaborasi internal terbanyak."""
    t = tabel[tabel["di_komponen_terbesar"]]
    fig, ax = plt.subplots(figsize=(12, 5))
    batang = ax.bar(range(len(t)), t["ukuran"], color=["#1f77b4" if u >= 50 else "#9e9e9e" for u in t["ukuran"]])
    ax.bar_label(batang, fontsize=8)
    ax.set_xticks(range(len(t)), [f"{k} · {n}" for k, n in zip(t.index, t["tokoh_utama"])],
                  rotation=50, ha="right", fontsize=8)
    ax.set(ylabel="Jumlah orang", title=f"{len(t)} komunitas Louvain di komponen terbesar (biru: ≥ 50 orang)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    path = os.path.join(HASIL_DIR, "ukuran_komunitas.png")
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return path


def uji_seed(G, partisi, seeds=range(10), simpan=True):
    """Jalankan ulang Louvain dengan seed lain; NMI dihitung terhadap partisi acuan."""
    simpul = list(G)
    acuan = [partisi[u] for u in simpul]
    baris = []
    for s in seeds:
        p, Q = kr.deteksi_louvain(G, seed=s)
        baris.append({"seed": s, "modularity": Q, "jumlah_komunitas": len(set(p.values())),
                      "NMI": NMI(acuan, [p[u] for u in simpul])})
    tabel = pd.DataFrame(baris).set_index("seed")
    if simpan:
        _simpan(tabel, "uji_seed_louvain.csv")
    return tabel


def modularity_acak(ulangan=5):
    """Modularity Louvain pada graf acak film-orang (lihat struktur.acak_film_orang). Karena tiap film
    membentuk kelompok lengkap, graf acak pun punya modularity cukup tinggi; inilah pembanding yang adil."""
    return pd.Series([kr.deteksi_louvain(struktur.acak_film_orang(SEED + i), seed=SEED)[1] for i in range(ulangan)],
                     index=[SEED + i for i in range(ulangan)], name="modularity_acak")


def _sutradara_utama():
    """Sutradara yang paling sering menyutradarai film tiap orang (seri: urutan abjad).
    Untuk sutradara, filmnya sendiri ikut dihitung."""
    data = pd.read_csv(FILE_FILM_ORANG, keep_default_na=False)
    sut = data.loc[data["peran"] == "sutradara", ["film", "id"]].drop_duplicates().rename(columns={"id": "sutradara"})
    pasangan = data[["film", "id"]].drop_duplicates().merge(sut, on="film")
    hitung = pasangan.groupby(["id", "sutradara"]).size().reset_index(name="n")
    hitung = hitung.sort_values(["id", "n", "sutradara"], ascending=[True, False, True])
    return hitung.drop_duplicates("id").set_index("id")["sutradara"].to_dict()


def pembentuk_komunitas(G, partisi, tabel_ukuran, n=10, simpan=True):
    """Studio atau sutradara? Dua jawaban:
    1. tabel n komunitas terbesar: porsi anggota dengan studio utama yang sama dan dengan
       sutradara utama yang sama (dihitung dari film yang benar-benar disutradarai);
    2. kecocokan seluruh partisi dengan pengelompokan per studio dan per sutradara (AMI,
       sudah dikoreksi terhadap kecocokan kebetulan)."""
    sutradara = _sutradara_utama()
    baris = []
    for k, r in tabel_ukuran.head(n).iterrows():
        isi = [u for u in G if partisi[u] == r["id_louvain"]]
        studio, ns = Counter(G.nodes[u]["studio_utama"] for u in isi if G.nodes[u]["studio_utama"]).most_common(1)[0]
        sut, nd = Counter(sutradara[u] for u in isi if u in sutradara).most_common(1)[0]
        baris.append({"komunitas": k, "ukuran": len(isi), "studio_terbanyak": studio, "persen_studio": 100 * ns / len(isi),
                      "sutradara_terbanyak": G.nodes[sut]["label"], "persen_sutradara": 100 * nd / len(isi)})
    tabel = pd.DataFrame(baris).set_index("komunitas")
    besar = max(nx.connected_components(G), key=len)
    pakai = [u for u in G if u in besar and G.nodes[u]["studio_utama"] and u in sutradara]
    kom = [partisi[u] for u in pakai]
    cocok = {"orang": len(pakai),
             "AMI_studio": AMI(kom, [G.nodes[u]["studio_utama"] for u in pakai]),
             "AMI_sutradara": AMI(kom, [sutradara[u] for u in pakai])}
    if simpan:
        _simpan(tabel, "pembentuk_komunitas.csv")
    return tabel, cocok


def _satu_tahun(tahun, maks_komunitas):
    G = kr._graf_satu_tahun(tahun)
    H = G.subgraph(max(nx.connected_components(G), key=len)).copy()
    mulai = time.time()
    tahap, terbaik, q_terbaik = [], None, -1
    for kom in nx.community.girvan_newman(H):
        q = nx.community.modularity(H, kom, weight="weight")
        tahap.append((len(kom), q))
        if q > q_terbaik:
            terbaik, q_terbaik = kom, q
        if len(kom) >= maks_komunitas:
            break
    detik_gn = time.time() - mulai
    mulai = time.time()
    p, Q = kr.deteksi_louvain(H, seed=SEED)
    detik_lv = time.time() - mulai
    label = {u: i for i, k in enumerate(terbaik) for u in k}
    a, b = [label[u] for u in H], [p[u] for u in H]
    return {"tahun": tahun, "simpul": len(H), "sisi": H.number_of_edges(),
            "komunitas_GN": len(terbaik), "Q_GN": q_terbaik,
            "komunitas_Louvain": len(set(b)), "Q_Louvain": Q, "NMI": NMI(a, b), "ARI": ARI(a, b),
            "detik_GN": detik_gn, "detik_Louvain": detik_lv}, tahap


def bandingkan_girvan_newman(tahun_sampel=TAHUN_SAMPEL, maks_komunitas=30, simpan=True):
    """Girvan-Newman pada komponen terbesar jaringan satu tahun, dicatat tiap tahap pemecahan sampai
    `maks_komunitas`. Tahap dengan modularity (berbobot) tertinggi dibandingkan dengan Louvain.
    Tiap tahun dihitung di proses terpisah supaya lebih cepat."""
    with ProcessPoolExecutor(max_workers=len(tahun_sampel)) as kolam:
        hasil = list(kolam.map(_satu_tahun, tahun_sampel, [maks_komunitas] * len(tahun_sampel)))
    tabel = pd.DataFrame([h[0] for h in hasil]).set_index("tahun")
    kurva = {h[0]["tahun"]: h[1] for h in hasil}
    if simpan:
        _simpan(tabel.drop(columns=["detik_GN", "detik_Louvain"]), "girvan_newman_vs_louvain.csv")
    return tabel, kurva


def plot_girvan_newman(tabel, kurva):
    fig, axes = plt.subplots(1, len(kurva), figsize=(14, 4), sharey=True)
    for ax, (tahun, tahap) in zip(axes, kurva.items()):
        r = tabel.loc[tahun]
        ax.plot(*zip(*tahap), "o-", ms=3, label="Girvan–Newman tiap tahap")
        ax.plot(r["komunitas_GN"], r["Q_GN"], "o", ms=9, mfc="none", color="crimson",
                label=f"Terbaik: {r['komunitas_GN']:.0f} komunitas, Q = {r['Q_GN']:.3f}")
        ax.axhline(r["Q_Louvain"], color="darkorange", ls="--",
                   label=f"Louvain: {r['komunitas_Louvain']:.0f} komunitas, Q = {r['Q_Louvain']:.3f}")
        ax.set(title=f"{tahun} ({r['simpul']:.0f} orang)", xlabel="Jumlah komunitas")
        ax.legend(fontsize=8, loc="lower right")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Modularity Q")
    fig.tight_layout()
    path = os.path.join(HASIL_DIR, "girvan_newman_vs_louvain.png")
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return path


def ekspor_gexf(G, partisi, sentral, tabel_ukuran):
    """GEXF untuk Gephi (komunitas + empat sentralitas) dan daftar komunitas tiap orang."""
    nomor = {r["id_louvain"]: k for k, r in tabel_ukuran.iterrows()}
    X = G.copy()
    for u in X:
        X.nodes[u]["komunitas"] = nomor[partisi[u]]
        for ukuran in ["degree", "closeness", "betweenness", "eigenvector"]:
            nilai = sentral.at[u, ukuran]
            if pd.notna(nilai):          # closeness dan eigenvector kosong di luar komponen terbesar
                X.nodes[u][ukuran] = float(nilai)
    path = os.path.join(HASIL_DIR, "jaringan_film_indonesia.gexf")
    nx.write_gexf(X, path)
    _simpan(pd.DataFrame({"id": list(G), "label": [G.nodes[u]["label"] for u in G],
                          "komunitas": [nomor[partisi[u]] for u in G]}), "partisi_louvain.csv", index=False)
    return path


if __name__ == "__main__":
    import sentralitas
    from statistik_awal import buat_graf

    G = buat_graf()
    partisi, Q = kr.deteksi_louvain(G, seed=SEED)
    tabel = ukuran_komunitas(G, partisi)
    print(f"Louvain: Q = {Q:.4f}, {len(tabel)} komunitas\n", tabel.head(24).round(3).to_string())
    print(plot_ukuran_komunitas(tabel))
    print(uji_seed(G, partisi).agg(["mean", "std", "min", "max"]).round(4).to_string())
    print(modularity_acak().round(4).to_string())
    pembentuk, cocok = pembentuk_komunitas(G, partisi, tabel)
    print(pembentuk.round(1).to_string(), cocok, sep="\n")
    tabel_gn, kurva = bandingkan_girvan_newman()
    print(tabel_gn.round(3).to_string())
    print(plot_girvan_newman(tabel_gn, kurva))
    print(ekspor_gexf(G, partisi, sentralitas.hitung_sentralitas(G, simpan=False), tabel))
