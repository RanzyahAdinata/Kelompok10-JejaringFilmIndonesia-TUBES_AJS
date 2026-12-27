"""
karakterisasi.py (Ranzyah, Tahap 3: Rumusan Masalah 3 — Komunitas & Karakterisasi)

1. Deteksi komunitas dengan Louvain berbobot dan uji kestabilan antar-seed.
2. Perbandingan Louvain vs Girvan-Newman pada jaringan satu tahun produksi (2019, 2020, 2025) dengan NMI.
3. Karakterisasi komunitas berdasarkan rumah produksi dominan, sutradara dominan, dan tokoh teratas.

Keluaran:
- 3_visualisasi_dan_laporan/hasil/girvan_newman_vs_louvain.csv
- 3_visualisasi_dan_laporan/hasil/karakterisasi_komunitas.csv
"""
import os
from collections import Counter
from itertools import combinations, islice

import community as community_louvain
import networkx as nx
import pandas as pd
from sklearn.metrics import normalized_mutual_info_score

import statistik_awal as sa

FOLDER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(FOLDER)
HASIL_DIR = os.path.join(FOLDER, "hasil")
SEED = 42


def deteksi_louvain(G, seed=SEED):
    """Deteksi komunitas Louvain berbobot dan hitung nilai modularity."""
    partisi = community_louvain.best_partition(G, weight="weight", random_state=seed)
    mod = community_louvain.modularity(partisi, G, weight="weight")
    return partisi, mod


def nomor_komunitas(partisi):
    """Nama komunitas menurut ukurannya: K1 terbesar, K2 berikutnya, dan seterusnya (sama dengan bagian C)."""
    ukuran = Counter(partisi.values())
    return {cid: f"K{i}" for i, (cid, _) in enumerate(ukuran.most_common(), start=1)}


def uji_kestabilan_louvain(G, seeds=(42, 7, 123)):
    """Memeriksa kestabilan partisi Louvain antar-seed dengan NMI."""
    partisi_list = []
    mod_list = []
    nodes = list(G.nodes())
    for s in seeds:
        p, m = deteksi_louvain(G, seed=s)
        partisi_list.append([p[n] for n in nodes])
        mod_list.append(m)

    nmi_pairs = []
    for i in range(len(seeds)):
        for j in range(i + 1, len(seeds)):
            nmi_pairs.append(normalized_mutual_info_score(partisi_list[i], partisi_list[j]))

    return {
        "seeds": list(seeds),
        "modularity_per_seed": [round(m, 4) for m in mod_list],
        "nmi_rata_rata": round(sum(nmi_pairs) / len(nmi_pairs), 4) if nmi_pairs else 1.0,
    }


def _graf_satu_tahun(tahun, root=ROOT):
    """Membangun graf kolaborasi satu tahun produksi dari film_orang_siap.csv."""
    path = os.path.join(root, "1_pengumpulan_data", "hasil", "bersih", "film_orang_siap.csv")
    df = pd.read_csv(path).fillna("")
    df = df[df["tahun"] == tahun]
    G = nx.Graph()
    for _, grp in df.groupby("film"):
        orang = sorted(grp["id"].unique())
        for u, v in combinations(orang, 2):
            if G.has_edge(u, v):
                G[u][v]["weight"] += 1
            else:
                G.add_edge(u, v, weight=1)
    return G


def bandingkan_girvan_newman(tahun_list=(2019, 2020, 2025), root=ROOT, seed=SEED, simpan=True):
    """Membandingkan Louvain dan Girvan-Newman pada komponen terbesar jaringan satu tahun."""
    baris = []
    for tahun in tahun_list:
        G_yr = _graf_satu_tahun(tahun, root=root)
        komp = max(nx.connected_components(G_yr), key=len)
        H = G_yr.subgraph(komp).copy()
        nodes = list(H.nodes())

        p_louvain, q_louvain = deteksi_louvain(H, seed=seed)
        k_louvain = len(set(p_louvain.values()))

        # Batasi pencarian level Girvan-Newman hingga k_louvain + 5 level agar efisien
        max_steps = min(max(k_louvain + 5, 10), H.number_of_nodes() - 1)
        gn_iter = nx.community.girvan_newman(H)
        best_q_gn = -1.0
        best_comms_gn = None
        for comms in islice(gn_iter, max_steps):
            comms_list = [set(c) for c in comms]
            q = nx.community.modularity(H, comms_list)
            if q > best_q_gn:
                best_q_gn = q
                best_comms_gn = comms_list

        p_gn = {}
        for cid, c in enumerate(best_comms_gn):
            for n in c:
                p_gn[n] = cid

        nmi = normalized_mutual_info_score(
            [p_louvain[n] for n in nodes],
            [p_gn[n] for n in nodes],
        )
        baris.append({
            "tahun": tahun,
            "simpul_komponen_terbesar": H.number_of_nodes(),
            "sisi_komponen_terbesar": H.number_of_edges(),
            "komunitas_louvain": k_louvain,
            "modularity_louvain": round(q_louvain, 4),
            "komunitas_girvan_newman": len(best_comms_gn),
            "modularity_girvan_newman": round(best_q_gn, 4),
            "nmi": round(nmi, 4),
        })

    df = pd.DataFrame(baris)
    if simpan:
        os.makedirs(HASIL_DIR, exist_ok=True)
        df.to_csv(os.path.join(HASIL_DIR, "girvan_newman_vs_louvain.csv"), index=False)
    return df


def film_disutradarai(root=ROOT):
    """Jumlah film yang DISUTRADARAI tiap orang. Kolom jumlah_film di nodes.csv tidak dipakai
    karena ikut menghitung film yang hanya diperankan."""
    path = os.path.join(root, "1_pengumpulan_data", "hasil", "bersih", "film_orang_siap.csv")
    df = pd.read_csv(path)
    return df[df["peran"] == "sutradara"].groupby("id")["film"].nunique().to_dict()


def karakterisasi_komunitas(G, partisi, top_n=10, simpan=True):
    """Mengkarakterisasi top_n komunitas terbesar berdasarkan rumah produksi & sutradara dominan.
    Sutradara dominan = anggota komunitas yang paling banyak menyutradarai film."""
    nomor = nomor_komunitas(partisi)
    disutradarai = film_disutradarai()
    kelompok = {}
    for node, cid in partisi.items():
        kelompok.setdefault(cid, []).append(node)

    terbesar = sorted(kelompok.items(), key=lambda x: len(x[1]), reverse=True)[:top_n]
    w_deg = dict(G.degree(weight="weight"))
    n_total = G.number_of_nodes()

    baris = []
    for cid, anggota in terbesar:
        studios = [G.nodes[n].get("studio_utama", "") for n in anggota if G.nodes[n].get("studio_utama", "")]
        studio_counts = Counter(studios)
        if studio_counts:
            studio_dom, jml_studio = studio_counts.most_common(1)[0]
            persen_studio = round(100 * jml_studio / len(anggota), 1)
        else:
            studio_dom, persen_studio = "-", 0.0

        sutradara = [n for n in anggota if n in disutradarai]
        sut_urut = sorted(sutradara, key=lambda n: (disutradarai[n], w_deg[n]), reverse=True)
        sut_dom = f"{G.nodes[sut_urut[0]]['label']} ({disutradarai[sut_urut[0]]} film)" if sut_urut else "-"

        tokoh_top3 = sorted(anggota, key=lambda n: w_deg[n], reverse=True)[:3]
        tokoh_str = ", ".join(f"{G.nodes[n]['label']} ({w_deg[n]})" for n in tokoh_top3)

        baris.append({
            "komunitas": nomor[cid],
            "komunitas_id": cid,
            "jumlah_simpul": len(anggota),
            "persen_jaringan": round(100 * len(anggota) / n_total, 2),
            "studio_dominan": studio_dom,
            "persen_studio_dominan": persen_studio,
            "jumlah_sutradara": len(sutradara),
            "sutradara_dominan": sut_dom,
            "tokoh_teratas": tokoh_str,
        })

    df = pd.DataFrame(baris)
    if simpan:
        os.makedirs(HASIL_DIR, exist_ok=True)
        df.to_csv(os.path.join(HASIL_DIR, "karakterisasi_komunitas.csv"), index=False)
    return df


if __name__ == "__main__":
    G = sa.buat_graf()
    partisi, mod = deteksi_louvain(G)
    print(f"Louvain: {len(set(partisi.values()))} komunitas, modularity = {mod:.4f}")
    print("Kestabilan:", uji_kestabilan_louvain(G))
    print("\n=== Perbandingan Louvain vs Girvan-Newman ===")
    print(bandingkan_girvan_newman().to_string(index=False))
    print("\n=== Karakterisasi 10 Komunitas Terbesar ===")
    print(karakterisasi_komunitas(G, partisi).to_string(index=False))
