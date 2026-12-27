import os
import sys
import json
import random
from collections import Counter
from itertools import combinations
from datetime import date

import pandas as pd
import networkx as nx

FOLDER = os.path.dirname(os.path.abspath(__file__))
BERSIH = os.path.join(FOLDER, "hasil", "bersih")
JARINGAN = os.path.join(FOLDER, "hasil", "jaringan")
os.makedirs(JARINGAN, exist_ok=True)

TAHUN_AWAL, TAHUN_AKHIR = 2011, 2025
PANJANG_PERIODE = 5
TAHUN_SAMPEL = [2021, 2022, 2023, 2024, 2025]
FILM_SAMPEL_PER_TAHUN = 10
SEED = 42
JEDA = 2.0
KONTAK = "https://github.com/RanzyahAdinata/Kelompok10-JejaringFilmIndonesia-TUBES_AJS"

PERIODE = {}
for awal in range(TAHUN_AWAL, TAHUN_AKHIR + 1, PANJANG_PERIODE):
    akhir = min(awal + PANJANG_PERIODE - 1, TAHUN_AKHIR)
    PERIODE[f"{awal}-{akhir}"] = (awal, akhir)


def paling_sering(daftar):
    daftar = [x for x in daftar if isinstance(x, str) and x.strip() != ""]
    if not daftar:
        return ""
    hitung = Counter(daftar)
    return max(hitung, key=hitung.get)


def peran_orang(daftar_peran):
    jenis = set(daftar_peran)
    if len(jenis) == 1:
        return jenis.pop()
    return "keduanya"


def buat_nodes(df):
    baris = []
    for id_orang, g in df.groupby("id"):
        baris.append({
            "id": id_orang,
            "label": paling_sering(g["nama"]),
            "peran": peran_orang(g["peran"]),
            "jumlah_film": g["film"].nunique(),
            "tahun_pertama": int(g["tahun"].min()),
            "studio_utama": paling_sering(g.drop_duplicates("film")["studio"]),
        })
    return pd.DataFrame(baris)


def buat_edges(df):
    kerja_sama = {}
    for (film, tahun), g in df.groupby(["film", "tahun"]):
        orang = sorted(g["id"].unique())
        for a, b in combinations(orang, 2):
            kerja_sama.setdefault((a, b), []).append((int(tahun), film))
    baris = []
    for (a, b), daftar in kerja_sama.items():
        daftar.sort()
        tahun = [t for t, _ in daftar]
        baris.append({
            "source": a,
            "target": b,
            "weight": len(daftar),
            "timestamp": tahun[0],
            "tahun_terakhir": tahun[-1],
            "film_bersama": "; ".join(f for _, f in daftar),
        })
    return pd.DataFrame(baris, columns=["source", "target", "weight", "timestamp", "tahun_terakhir", "film_bersama"])


def simpan(nama, df):
    nodes, edges = buat_nodes(df), buat_edges(df)
    folder = os.path.join(JARINGAN, nama)
    os.makedirs(folder, exist_ok=True)
    nodes.to_csv(os.path.join(folder, "nodes.csv"), index=False)
    edges.to_csv(os.path.join(folder, "edges.csv"), index=False)
    print(f"{nama:10s}: {df['film'].nunique():5d} film, {len(nodes):5d} simpul, {len(edges):6d} sisi")
    return {"film": int(df["film"].nunique()), "simpul": len(nodes), "sisi": len(edges)}


def ambil_sampel(df):
    random.seed(SEED)
    film = []
    for t in TAHUN_SAMPEL:
        daftar = sorted(df.loc[df["tahun"] == t, "film"].unique())
        film += random.sample(daftar, min(FILM_SAMPEL_PER_TAHUN, len(daftar)))
    return df[df["film"].isin(film)]


def tulis_metadata(ukuran):
    with open(os.path.join(BERSIH, "prapemrosesan.json"), encoding="utf-8") as f:
        prapros = json.load(f)
    meta = {
        "judul": "Jaringan Kolaborasi Film Indonesia 2011-2025",
        "kelompok": "Kelompok 10, Domain 10 Industri Kreatif",
        "sumber": ["Wikipedia bahasa Indonesia (MediaWiki API)", "Wikidata P569 (hanya untuk saring umur, tidak disimpan)"],
        "tanggal_dibuat": str(date.today()),
        "user_agent": f"TubesAJS-Kelompok10/1.0 (tugas kuliah SNA; {KONTAK})",
        "jeda_detik": JEDA,
        "lisensi": "CC BY-SA 4.0",
        "jenis_jaringan": "satu mode, tak berarah, berbobot, bertanggal (proyeksi orang-film)",
        "simpul": "sutradara dan maksimal 5 pemeran utama dari infobox film",
        "sisi": "dua orang terlibat di film yang sama",
        "atribut_simpul": {
            "id": "wiki:<judul halaman> atau nama:<nama dinormalisasi>",
            "label": "nama yang paling sering tertulis di infobox",
            "peran": "sutradara, pemeran, atau keduanya",
            "jumlah_film": "jumlah film berbeda",
            "tahun_pertama": "tahun film pertama",
            "studio_utama": "studio yang paling sering di film-filmnya",
        },
        "atribut_sisi": {
            "weight": "jumlah film bersama",
            "timestamp": "tahun film bersama pertama",
            "tahun_terakhir": "tahun film bersama terakhir",
            "film_bersama": "judul film bersama, dipisah titik koma",
        },
        "periode": list(PERIODE),
        "etika": {
            "anonimisasi": "tidak, semua simpul tokoh publik dewasa di kredit resmi film",
            "di_bawah_umur": "dikeluarkan bila tahun rilis - tahun lahir < 19",
            "data_sensitif": "tidak diambil",
        },
        "prapemrosesan": prapros,
        "ukuran": ukuran,
        "versi": {"python": sys.version.split()[0], "pandas": pd.__version__, "networkx": nx.__version__},
    }
    with open(os.path.join(JARINGAN, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)

    g = ukuran["gabungan"]
    per_periode = ", ".join(f"{p} ({ukuran[p]['simpul']} simpul, {ukuran[p]['sisi']} sisi)" for p in PERIODE)
    teks = f"""# Datasheet: Jaringan Kolaborasi Film Indonesia 2011-2025

## 1. Motivasi
Dibuat untuk Tugas Besar Analisis Jejaring Sosial (Kelompok 10, domain industri kreatif) untuk mempelajari komunitas produksi, figur jembatan, dan perubahan struktur industri film Indonesia.

## 2. Komposisi
- Jaringan gabungan: {g['film']} film, {g['simpul']} simpul (sutradara dan pemeran utama), {g['sisi']} sisi.
- Jaringan per periode: {per_periode}.
- Atribut simpul: {', '.join(meta['atribut_simpul'])}.
- Atribut sisi: source, target, {', '.join(meta['atribut_sisi'])}.

## 3. Proses pengumpulan
MediaWiki API id.wikipedia.org (kategori film Indonesia per tahun, lalu infobox tiap film), jeda {JEDA} detik, User-Agent `{meta['user_agent']}`. Tahun lahir dari Wikidata. Film ber-infobox: {prapros['film_ber_infobox']}, tanpa infobox: {prapros['film_tanpa_infobox']}.

## 4. Prapemrosesan
Pembersihan teks nama, penyamaan redirect ({prapros['judul_disamakan_redirect']} judul), ID `wiki:`/`nama:`, penyaringan di bawah umur ({prapros['orang_dikeluarkan_di_bawah_umur']} orang dikeluarkan, {prapros['orang_tidak_bisa_dicek_umurnya']} tidak bisa dicek), lalu proyeksi dua mode ke satu mode.

## 5. Penggunaan
Analisis jaringan sosial (sentralitas, komunitas, temporal). Tidak untuk menilai individu di luar konteks akademik.

## 6. Distribusi
Lisensi {meta['lisensi']}, mengikuti lisensi Wikipedia. Repositori: {KONTAK}.

## 7. Pemeliharaan
Dikelola Kelompok 10. Data mencerminkan Wikipedia per tanggal pengambilan; perubahan artikel setelahnya tidak tercakup.
"""
    with open(os.path.join(JARINGAN, "datasheet.md"), "w", encoding="utf-8") as f:
        f.write(teks)
    print("metadata.json dan datasheet.md disimpan di", JARINGAN)


def main():
    df = pd.read_csv(os.path.join(BERSIH, "film_orang.csv"))
    df["studio"] = df["studio"].fillna("")

    ukuran = {"gabungan": simpan("gabungan", df)}
    for nama, (awal, akhir) in PERIODE.items():
        ukuran[nama] = simpan(nama, df[df["tahun"].between(awal, akhir)])
    ukuran["sampel"] = simpan("sampel", ambil_sampel(df))
    if ukuran["sampel"]["simpul"] < 50:
        print("PERINGATAN: sampel kurang dari 50 simpul")

    tulis_metadata(ukuran)


if __name__ == "__main__":
    main()
