import json
import os
import re
from collections import Counter
from datetime import date
from itertools import combinations

import pandas as pd

import pipeline

PILOT_TAHUN = 2020
PILOT_DIR = os.path.join(pipeline.FOLDER, "hasil", "pilot")
os.makedirs(PILOT_DIR, exist_ok=True)


def jalankan_pilot():
    judul_df = pipeline.tahap_a()
    pilot_judul = judul_df[judul_df["tahun"] == PILOT_TAHUN]
    pipeline.tahap_b(pilot_judul, ulang=[])

    file_orang = os.path.join(pipeline.MENTAH, f"film_orang_{PILOT_TAHUN}.csv")
    file_lewat = os.path.join(pipeline.MENTAH, f"film_dilewati_{PILOT_TAHUN}.csv")
    df = pd.read_csv(file_orang)
    lewat = pd.read_csv(file_lewat)
    df["studio"] = df["studio"].fillna("")
    n_awal = len(df)

    # Pembersihan mengikuti tahap_c di pipeline.py
    judul_link = df.loc[df["ada_link"], "nama"].unique()
    peta = pipeline.samakan_redirect(judul_link)
    df["judul_wiki"] = [peta.get(n, n) if l else "" for n, l in zip(df["nama"], df["ada_link"])]
    df["id"] = [
        ("wiki:" + re.sub(r"\s+", "_", w.strip().lower())) if l else ("nama:" + re.sub(r"\s+", "_", n.strip().lower()))
        for n, w, l in zip(df["nama"], df["judul_wiki"], df["ada_link"])
    ]
    n_redirect = sum(1 for j in judul_link if peta.get(j, j) != j)

    lahir = df["judul_wiki"].map(pipeline.ambil_tahun_lahir(df.loc[df["ada_link"], "judul_wiki"].unique()))
    di_bawah_umur = (df["tahun"] - lahir) < pipeline.BATAS_UMUR
    n_orang_anak = df.loc[di_bawah_umur, "id"].nunique()
    n_tidak_dicek = df.loc[lahir.isna(), "id"].nunique()
    df = df[~di_bawah_umur]

    df = df[["film", "tahun", "id", "nama", "peran", "urutan", "studio"]]
    df = df.drop_duplicates(subset=["film", "id", "peran"]).reset_index(drop=True)
    df.to_csv(os.path.join(PILOT_DIR, "pilot_film_orang.csv"), index=False)

    # Proyeksi ke graf kolaborasi (simpul = orang, sisi = pernah terlibat dalam satu film)
    nodes_rows = []
    for node_id, grp in df.groupby("id"):
        label = grp["nama"].mode().iloc[0]
        peran_counts = Counter(grp["peran"])
        peran_dominan = peran_counts.most_common(1)[0][0]
        daftar_peran = ";".join(sorted(peran_counts.keys()))
        studios = [s for s in grp["studio"] if s]
        studio_terbanyak = Counter(studios).most_common(1)[0][0] if studios else ""
        nodes_rows.append({
            "id": node_id,
            "label": label,
            "peran_dominan": peran_dominan,
            "daftar_peran": daftar_peran,
            "jumlah_film": int(grp["film"].nunique()),
            "studio_terbanyak": studio_terbanyak,
        })
    nodes_df = pd.DataFrame(nodes_rows).sort_values("jumlah_film", ascending=False).reset_index(drop=True)
    nodes_df.to_csv(os.path.join(PILOT_DIR, "pilot_nodes.csv"), index=False)

    edge_map = {}
    for film, grp in df.groupby("film"):
        orang_unik = sorted(grp["id"].unique())
        for u, v in combinations(orang_unik, 2):
            edge_map.setdefault((u, v), []).append(film)

    edges_rows = [
        {"source": u, "target": v, "weight": len(films), "daftar_film": "; ".join(films)}
        for (u, v), films in edge_map.items()
    ]
    edges_df = pd.DataFrame(edges_rows).sort_values("weight", ascending=False).reset_index(drop=True)
    edges_df.to_csv(os.path.join(PILOT_DIR, "pilot_edges.csv"), index=False)

    rasio_infobox = df["film"].nunique() / max(len(pilot_judul), 1)
    est_film_infobox = round(len(judul_df) * rasio_infobox)
    ringkasan = {
        "tanggal_proses": str(date.today()),
        "pilot_tahun": PILOT_TAHUN,
        "total_judul_2011_2025": int(len(judul_df)),
        "pilot_total_judul": int(len(pilot_judul)),
        "pilot_film_ber_infobox": int(df["film"].nunique()),
        "pilot_film_tanpa_infobox": int(len(lewat)),
        "pilot_baris_mentah": int(n_awal),
        "pilot_baris_bersih": int(len(df)),
        "pilot_judul_disamakan_redirect": int(n_redirect),
        "pilot_orang_dikeluarkan_di_bawah_umur": int(n_orang_anak),
        "pilot_orang_tidak_bisa_dicek_umurnya": int(n_tidak_dicek),
        "pilot_jumlah_simpul": int(len(nodes_df)),
        "pilot_jumlah_sisi": int(len(edges_df)),
        "estimasi_film_ber_infobox_2011_2025": int(est_film_infobox),
    }
    with open(os.path.join(PILOT_DIR, "ringkasan_pilot.json"), "w", encoding="utf-8") as f:
        json.dump(ringkasan, f, indent=2, ensure_ascii=False)

    print("\n=== RINGKASAN PILOT TAHAP 1 ===")
    print(json.dumps(ringkasan, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    jalankan_pilot()
