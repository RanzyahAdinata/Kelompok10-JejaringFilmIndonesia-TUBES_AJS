"""
bentuk_jaringan.py  (Syahdan, Tahap 2)

Mengubah data film-orang menjadi jaringan kolaborasi orang-orang (proyeksi satu mode).
  simpul : satu orang (sutradara atau salah satu dari 6 pemeran teratas)
  sisi   : dua orang pernah terlibat di film yang sama (tidak berarah)
  weight : jumlah film bersama

Masukan : hasil/bersih/film_orang_siap.csv  (keluaran bersihkan.py)
Keluaran: ../nodes.csv, ../edges.csv, ../metadata.json   (berkas wajib, di folder utama repo)
          hasil/periode/nodes_<awal>_<akhir>.csv dan edges_<awal>_<akhir>.csv

Cara menjalankan:  python bentuk_jaringan.py
"""
import os
import json
from collections import Counter
from datetime import date
from itertools import combinations

import pandas as pd

import ambil_data as ad
import bersihkan as bs

PERIODE = {
    "sebelum_pandemi": (2016, 2019),
    "selama_pandemi": (2020, 2021),
    "sesudah_pandemi": (2022, 2025),
}
FOLDER_REPO = os.path.dirname(ad.FOLDER)
FOLDER_PERIODE = os.path.join(ad.FOLDER, "hasil", "periode")


def nama_tersering(daftar_nama):
    """Label simpul: nama yang paling sering tercantum, tanpa keterangan dalam kurung."""
    hitung = Counter(bs.POLA_KETERANGAN.sub("", n) or n for n in daftar_nama)
    terbanyak = max(hitung.values())
    return sorted(n for n, k in hitung.items() if k == terbanyak)[0]     # seri -> urut abjad


def studio_tersering(daftar_studio):
    daftar_studio = [s for s in daftar_studio if s]
    if not daftar_studio:
        return ""
    hitung = Counter(daftar_studio)
    terbanyak = max(hitung.values())
    return sorted(s for s, k in hitung.items() if k == terbanyak)[0]


def buat_simpul(data):
    baris = []
    for id_orang, grup in data.groupby("id", sort=True):
        peran = set(grup["peran"])
        per_film = grup.drop_duplicates("film")      # studio dihitung per film, bukan per baris
        baris.append({
            "id": id_orang,
            "label": nama_tersering(grup["nama"]),
            "peran": "keduanya" if len(peran) > 1 else peran.pop(),
            "jumlah_film": int(grup["film"].nunique()),
            "tahun_pertama": int(grup["tahun"].min()),
            "studio_utama": studio_tersering(per_film["studio"]),
        })
    return pd.DataFrame(baris, columns=["id", "label", "peran", "jumlah_film", "tahun_pertama", "studio_utama"])


def buat_sisi(data):
    """Setiap pasangan orang dalam satu film dihubungkan. Film dengan k orang menghasilkan k(k-1)/2 sisi."""
    tahun_film = data.drop_duplicates("film").set_index("film")["tahun"].to_dict()
    film_bersama = {}
    for film, grup in data.groupby("film", sort=True):
        orang = sorted(set(grup["id"]))
        for u, v in combinations(orang, 2):          # u < v, tanpa simpul ke dirinya sendiri
            film_bersama.setdefault((u, v), []).append(film)
    baris = []
    for (u, v), daftar_film in film_bersama.items():
        tahun = [tahun_film[f] for f in daftar_film]
        baris.append({
            "source": u, "target": v,
            "weight": len(daftar_film),
            "timestamp": min(tahun),
            "tahun_terakhir": max(tahun),
            "film_bersama": "; ".join(sorted(daftar_film, key=lambda f: (tahun_film[f], f))),
        })
    kolom = ["source", "target", "weight", "timestamp", "tahun_terakhir", "film_bersama"]
    return pd.DataFrame(baris, columns=kolom).sort_values(["source", "target"]).reset_index(drop=True)


def periksa(simpul, sisi, nama):
    """Cek dasar: id unik, tanpa self-loop, tanpa sisi ganda, dan semua sisi merujuk simpul yang ada."""
    assert simpul["id"].is_unique, f"{nama}: id simpul tidak unik"
    assert not (sisi["source"] == sisi["target"]).any(), f"{nama}: ada self-loop"
    assert not sisi.duplicated(["source", "target"]).any(), f"{nama}: ada sisi ganda"
    assert set(sisi["source"]) | set(sisi["target"]) <= set(simpul["id"]), f"{nama}: sisi merujuk simpul tak dikenal"
    # kandidat simpul ganda: label sama tetapi id berbeda (bahan validasi alias)
    kunci = simpul["label"].str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
    ganda = simpul[kunci.duplicated(keep=False)]
    print(f"{nama}: {len(simpul)} simpul, {len(sisi)} sisi, lolos pemeriksaan")
    if nama.startswith("gabungan"):
        # syarat deskripsi tugas: minimal 200 simpul dan 500 sisi
        assert len(simpul) >= 200 and len(sisi) >= 500, "ukuran di bawah syarat minimal 200 simpul dan 500 sisi"
        print("  memenuhi syarat minimal 200 simpul dan 500 sisi")
    if len(ganda):
        print(f"  PERINGATAN: {len(ganda)} simpul berlabel sama dengan id berbeda: {ganda['id'].tolist()}")


def buat_metadata(data, simpul, sisi, ringkasan_periode, log):
    return {
        "nama_dataset": "Jejaring Kolaborasi Perfilman Indonesia 2016-2025 (Kelompok 10)",
        "domain": "Industri kreatif Indonesia (perfilman)",
        "definisi_simpul": ("Individu sutradara atau pemeran (6 pemeran teratas pada infobox) film berkategori "
                            "'Film Indonesia tahun <T>' di Wikipedia bahasa Indonesia, 2016-2025. "
                            "id = 'wiki:<judul_halaman>' bila punya halaman Wikipedia (setelah redirect disamakan), "
                            "atau 'nama:<nama_ternormalisasi>' bila tidak."),
        "definisi_sisi": ("Dua individu pernah terlibat dalam satu film yang sama. weight = jumlah film bersama; "
                          "timestamp = tahun film bersama pertama; tahun_terakhir = tahun film bersama terakhir; "
                          "film_bersama = judul film dipisah '; '."),
        "berarah": False,
        "berbobot": True,
        "bertanggal": True,
        "jumlah_simpul": int(len(simpul)),
        "jumlah_sisi": int(len(sisi)),
        "jumlah_film": int(data["film"].nunique()),
        "rentang_waktu": {"awal": ad.TAHUN_AWAL, "akhir": ad.TAHUN_AKHIR},
        "periode": ringkasan_periode,
        "dasar_periode": ("Sebelum pandemi 2016-2019; selama pandemi 2020-2021 (produksi dan penayangan film "
                          "terhenti sejak April 2020); sesudah pandemi 2022-2025."),
        "atribut_simpul": {
            "id": "pengenal unik",
            "label": "nama yang paling sering tercantum (tanpa keterangan dalam kurung)",
            "peran": "sutradara / pemeran / keduanya",
            "jumlah_film": "jumlah film unik 2016-2025",
            "tahun_pertama": "tahun film pertama dalam rentang 2016-2025",
            "studio_utama": "rumah produksi yang paling sering muncul pada film-filmnya (kosong bila tidak tercatat)"},
        "atribut_sisi": {
            "source": "id simpul (urutan abjad lebih kecil)", "target": "id simpul",
            "weight": "jumlah film bersama", "timestamp": "tahun film bersama pertama",
            "tahun_terakhir": "tahun film bersama terakhir", "film_bersama": "judul film bersama"},
        "sumber": ["Wikipedia bahasa Indonesia via MediaWiki API (https://id.wikipedia.org/w/api.php)",
                   "Wikidata via Wikidata API (https://www.wikidata.org/w/api.php), hanya untuk filter usia"],
        "lisensi": "CC BY-SA 4.0",
        "pembersihan": {k: v for k, v in log.items() if k != "peta_penyatuan"},
        "tanggal_dibuat": str(date.today()),
        "pembuat": "Kelompok 10 Analisis Jejaring Sosial, S1 Informatika Telkom University",
    }


def main():
    os.makedirs(FOLDER_PERIODE, exist_ok=True)
    # keep_default_na=False: teks kosong tetap "" dan tidak berubah menjadi NaN
    data = pd.read_csv(bs.FILE_KELUARAN, keep_default_na=False)
    with open(bs.FILE_LOG, encoding="utf-8") as f:
        log = json.load(f)

    # jaringan gabungan 2016-2025
    simpul = buat_simpul(data)
    sisi = buat_sisi(data)
    periksa(simpul, sisi, "gabungan 2016-2025")

    # jaringan per periode
    ringkasan_periode = {}
    for nama, (awal, akhir) in PERIODE.items():
        data_periode = data[(data["tahun"] >= awal) & (data["tahun"] <= akhir)]
        simpul_p, sisi_p = buat_simpul(data_periode), buat_sisi(data_periode)
        periksa(simpul_p, sisi_p, nama)
        simpul_p.to_csv(os.path.join(FOLDER_PERIODE, f"nodes_{awal}_{akhir}.csv"), index=False)
        sisi_p.to_csv(os.path.join(FOLDER_PERIODE, f"edges_{awal}_{akhir}.csv"), index=False)
        ringkasan_periode[nama] = {"tahun": f"{awal}-{akhir}", "jumlah_film": int(data_periode["film"].nunique()),
                                   "jumlah_simpul": len(simpul_p), "jumlah_sisi": len(sisi_p)}

    simpul.to_csv(os.path.join(FOLDER_REPO, "nodes.csv"), index=False)
    sisi.to_csv(os.path.join(FOLDER_REPO, "edges.csv"), index=False)
    with open(os.path.join(FOLDER_REPO, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(buat_metadata(data, simpul, sisi, ringkasan_periode, log), f, indent=2, ensure_ascii=False)

    print("\nRingkasan:")
    print(f"  gabungan 2016-2025: {len(simpul)} simpul, {len(sisi)} sisi")
    for nama, isi in ringkasan_periode.items():
        print(f"  {nama} ({isi['tahun']}): {isi['jumlah_film']} film, {isi['jumlah_simpul']} simpul, {isi['jumlah_sisi']} sisi")
    print("Angka 6 Desember 2026: gabungan 2.128 simpul dan 13.455 sisi; "
          "1.291/6.174, 671/2.370, 1.064/5.306 per periode.")


if __name__ == "__main__":
    main()
